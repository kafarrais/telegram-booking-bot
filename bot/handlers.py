"""Логика диалога с клиентом и команды владельца."""

from __future__ import annotations

import html
import re
from datetime import date, datetime, timedelta

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from . import keyboards as kb
from .config import SERVICES_BY_CODE, Settings
from .db import Booking, Database, SlotTakenError
from .slots import free_slots, working_days
from .texts import all_variants, t

router = Router()


class BookingForm(StatesGroup):
    service = State()
    date = State()
    time = State()
    name = State()
    phone = State()
    confirm = State()


PHONE_RE = re.compile(r"^\+?[\d\s\-()]{9,20}$")


def normalize_phone(phone: str) -> str:
    """'380961234567', '+380 96 123-45-67' -> '+380961234567'. Местный '0961234567' оставляем как есть."""
    digits = re.sub(r"\D", "", phone)
    return f"+{digits}" if phone.strip().startswith("+") or len(digits) >= 11 else digits


def local_now(settings: Settings) -> datetime:
    """Текущее время заведения без часового пояса (так хранится в БД)."""
    return datetime.now(settings.tz).replace(tzinfo=None, second=0, microsecond=0)


async def slots_for(db: Database, settings: Settings, day: date, minutes: int) -> list[datetime]:
    day_start = datetime.combine(day, datetime.min.time())
    busy = await db.busy_intervals(day_start, day_start + timedelta(days=1))
    return free_slots(day, minutes, busy, settings.open_time, settings.close_time,
                      settings.slot_step_min, local_now(settings))


async def available_days(db: Database, settings: Settings, minutes: int) -> list[date]:
    days = working_days(local_now(settings).date(), settings.days_ahead, settings.days_off)
    return [d for d in days if await slots_for(db, settings, d, minutes)]


def booking_text(lang: str, b: Booking) -> dict:
    service = SERVICES_BY_CODE[b.service_code]
    return {"service": service.name[lang], "date": kb.fmt_date(lang, b.start_at.date()),
            "time": f"{b.start_at:%H:%M}"}


async def notify_admins(bot: Bot, settings: Settings, text: str) -> None:
    for admin_id in settings.admin_ids:
        try:
            await bot.send_message(admin_id, text)
        except Exception:  # админ мог не запускать бота — это не должно ломать запись
            pass


# --- старт и язык -------------------------------------------------------------
@router.message(CommandStart())
async def start(message: Message, state: FSMContext, db: Database, settings: Settings, lang: str | None):
    await state.clear()
    if lang is None:
        await message.answer(t("ru", "choose_lang"), reply_markup=kb.languages())
        return
    await message.answer(t(lang, "welcome", business=settings.business_name), reply_markup=kb.main_menu(lang))


@router.message(F.text.in_(all_variants("btn_lang")))
async def change_lang(message: Message):
    await message.answer(t("ru", "choose_lang"), reply_markup=kb.languages())


@router.callback_query(kb.LangCb.filter())
async def set_lang(call: CallbackQuery, callback_data: kb.LangCb, db: Database, settings: Settings):
    lang = callback_data.code
    await db.set_lang(call.from_user.id, lang)
    await call.message.delete()
    await call.message.answer(t(lang, "welcome", business=settings.business_name), reply_markup=kb.main_menu(lang))
    await call.answer()


@router.message(F.text.in_(all_variants("btn_info")))
async def info(message: Message, settings: Settings, lang: str):
    await message.answer(t(lang, "info", business=settings.business_name, address=settings.address,
                           phone=settings.phone, open=f"{settings.open_time:%H:%M}",
                           close=f"{settings.close_time:%H:%M}"))


# --- запись: услуга → дата → время ------------------------------------------
@router.message(F.text.in_(all_variants("btn_book")))
async def book(message: Message, state: FSMContext, lang: str):
    await state.clear()
    await state.set_state(BookingForm.service)
    await message.answer(t(lang, "choose_service"), reply_markup=kb.services(lang))


@router.callback_query(kb.NavCb.filter(F.action == "services"))
async def back_to_services(call: CallbackQuery, state: FSMContext, lang: str):
    await state.set_state(BookingForm.service)
    await call.message.edit_text(t(lang, "choose_service"), reply_markup=kb.services(lang))
    await call.answer()


@router.callback_query(kb.ServiceCb.filter())
async def choose_service(call: CallbackQuery, callback_data: kb.ServiceCb, state: FSMContext,
                         db: Database, settings: Settings, lang: str):
    await state.update_data(service=callback_data.code)
    await show_dates(call, state, db, settings, lang)


@router.callback_query(kb.NavCb.filter(F.action == "dates"))
async def show_dates(call: CallbackQuery, state: FSMContext, db: Database, settings: Settings, lang: str):
    data = await state.get_data()
    service = SERVICES_BY_CODE.get(data.get("service"))
    if service is None:
        return await back_to_services(call, state, lang)
    await state.set_state(BookingForm.date)
    days = await available_days(db, settings, service.minutes)
    await call.message.edit_text(t(lang, "choose_date", service=service.name[lang]),
                                 reply_markup=kb.dates(lang, days))
    await call.answer()


@router.callback_query(kb.DateCb.filter())
async def choose_date(call: CallbackQuery, callback_data: kb.DateCb, state: FSMContext,
                      db: Database, settings: Settings, lang: str):
    data = await state.get_data()
    service = SERVICES_BY_CODE.get(data.get("service"))
    if service is None:
        return await back_to_services(call, state, lang)
    day = datetime.strptime(callback_data.day, "%Y%m%d").date()
    slots = await slots_for(db, settings, day, service.minutes)
    if not slots:
        return await call.answer(t(lang, "no_slots"), show_alert=True)
    await state.update_data(day=callback_data.day)
    await state.set_state(BookingForm.time)
    await call.message.edit_text(
        t(lang, "choose_time", service=service.name[lang], date=kb.fmt_date(lang, day)),
        reply_markup=kb.times(lang, slots),
    )
    await call.answer()


@router.callback_query(kb.TimeCb.filter())
async def choose_time(call: CallbackQuery, callback_data: kb.TimeCb, state: FSMContext, lang: str):
    await state.update_data(hhmm=callback_data.hhmm)
    await state.set_state(BookingForm.name)
    data = await state.get_data()
    service = SERVICES_BY_CODE.get(data.get("service"))
    if service is None or "day" not in data:
        return await back_to_services(call, state, lang)
    day = datetime.strptime(data["day"], "%Y%m%d").date()
    # кнопки убираем, а выбор оставляем в истории чата
    await call.message.edit_text(t(lang, "chosen", service=service.name[lang], date=kb.fmt_date(lang, day),
                                   time=f"{callback_data.hhmm[:2]}:{callback_data.hhmm[2:]}"))
    await call.message.answer(t(lang, "ask_name"), reply_markup=kb.ask_name(lang, call.from_user.first_name))
    await call.answer()


# --- имя и телефон --------------------------------------------------------------
@router.message(F.text.in_(all_variants("btn_cancel")))
async def abort_text(message: Message, state: FSMContext, lang: str):
    await state.clear()
    await message.answer(t(lang, "aborted"), reply_markup=kb.main_menu(lang))


@router.message(BookingForm.name, F.text)
async def got_name(message: Message, state: FSMContext, lang: str):
    name = message.text.strip()
    prefix = t(lang, "btn_use_name", name="")
    if name.startswith(prefix):
        name = name[len(prefix):]
    await state.update_data(name=name[:60])
    await state.set_state(BookingForm.phone)
    await message.answer(t(lang, "ask_phone"), reply_markup=kb.ask_phone(lang))


@router.message(BookingForm.phone, F.contact | F.text)
async def got_phone(message: Message, state: FSMContext, lang: str):
    phone = message.contact.phone_number if message.contact else message.text.strip()
    if not PHONE_RE.match(phone):
        return await message.answer(t(lang, "bad_phone"))
    phone = normalize_phone(phone)
    await state.update_data(phone=phone)
    await state.set_state(BookingForm.confirm)

    data = await state.get_data()
    service = SERVICES_BY_CODE[data["service"]]
    day = datetime.strptime(data["day"], "%Y%m%d").date()
    await message.answer(
        t(lang, "confirm", service=service.name[lang], date=kb.fmt_date(lang, day),
          time=f"{data['hhmm'][:2]}:{data['hhmm'][2:]}", minutes=service.minutes, price=service.price,
          name=html.escape(data["name"]), phone=html.escape(phone)),
        reply_markup=kb.confirm(lang),
    )


# --- подтверждение ----------------------------------------------------------------
@router.callback_query(BookingForm.confirm, kb.NavCb.filter(F.action == "confirm"))
async def confirm(call: CallbackQuery, state: FSMContext, db: Database, settings: Settings,
                  bot: Bot, lang: str):
    data = await state.get_data()
    service = SERVICES_BY_CODE[data["service"]]
    start_at = datetime.strptime(data["day"] + data["hhmm"], "%Y%m%d%H%M")

    if start_at <= local_now(settings):
        await call.message.edit_text(t(lang, "slot_taken"))
        return await call.answer()
    try:
        booking = await db.create_booking(call.from_user.id, data["name"], data["phone"],
                                          service.code, start_at, service.minutes)
    except SlotTakenError:
        slots = await slots_for(db, settings, start_at.date(), service.minutes)
        await state.set_state(BookingForm.time)
        await call.message.edit_text(t(lang, "slot_taken"), reply_markup=kb.times(lang, slots))
        return await call.answer()

    await state.clear()
    # карточка остаётся в чате без кнопок, а меню возвращается с новым сообщением
    await call.message.edit_reply_markup(reply_markup=None)
    await call.message.answer(t(lang, "booked"), reply_markup=kb.main_menu(lang))
    await call.answer()

    who = f"@{call.from_user.username}" if call.from_user.username else f"id {call.from_user.id}"
    await notify_admins(bot, settings, (
        f"🆕 Новая запись #{booking.id}\n"
        f"💈 {service.name['ru']}\n📅 {kb.fmt_date('ru', start_at.date())}, {start_at:%H:%M}\n"
        f"👤 {html.escape(booking.client_name)} ({who})\n📱 {html.escape(booking.phone)}"
    ))


@router.callback_query(kb.NavCb.filter(F.action.in_({"abort", "confirm"})))
async def abort_inline(call: CallbackQuery, state: FSMContext, lang: str):
    """Отмена — или старая кнопка «Подтвердить», когда диалог уже сброшен."""
    await state.clear()
    await call.message.edit_reply_markup(reply_markup=None)
    await call.message.answer(t(lang, "aborted"), reply_markup=kb.main_menu(lang))
    await call.answer()


# --- мои записи ---------------------------------------------------------------------
@router.message(F.text.in_(all_variants("btn_my")))
async def my_bookings(message: Message, db: Database, settings: Settings, lang: str):
    items = await db.user_upcoming(message.from_user.id, local_now(settings))
    if not items:
        return await message.answer(t(lang, "my_empty"))
    lines = [t(lang, "my_title")] + [t(lang, "my_line", **booking_text(lang, b)) for b in items]
    await message.answer("\n".join(lines), reply_markup=kb.my_bookings(lang, [(b.id, b.start_at) for b in items]))


@router.callback_query(kb.CancelCb.filter())
async def cancel_booking(call: CallbackQuery, callback_data: kb.CancelCb, db: Database,
                         settings: Settings, bot: Bot, lang: str):
    booking = await db.cancel(callback_data.booking_id, user_id=call.from_user.id)
    if booking is None:
        return await call.answer(t(lang, "cancel_failed"), show_alert=True)
    info = booking_text(lang, booking)
    await call.message.edit_text(t(lang, "cancelled", date=info["date"], time=info["time"]))
    await call.answer()
    await notify_admins(bot, settings, (
        f"❌ Отмена записи #{booking.id}\n"
        f"📅 {kb.fmt_date('ru', booking.start_at.date())}, {booking.start_at:%H:%M}\n"
        f"👤 {html.escape(booking.client_name)}, 📱 {html.escape(booking.phone)}"
    ))


# --- команды владельца ---------------------------------------------------------------
def schedule_text(title: str, bookings: list[Booking]) -> str:
    if not bookings:
        return f"{title}\nЗаписей нет."
    lines = [title]
    for b in bookings:
        lines.append(f"{b.start_at:%H:%M}–{b.end_at:%H:%M} {SERVICES_BY_CODE[b.service_code].name['ru']} — "
                     f"{html.escape(b.client_name)}, {html.escape(b.phone)} (#{b.id})")
    return "\n".join(lines)


@router.message(Command("today", "tomorrow"))
async def admin_schedule(message: Message, db: Database, settings: Settings):
    if message.from_user.id not in settings.admin_ids:
        return
    offset = 1 if message.text.startswith("/tomorrow") else 0
    day = local_now(settings).date() + timedelta(days=offset)
    day_start = datetime.combine(day, datetime.min.time())
    bookings = await db.day_schedule(day_start, day_start + timedelta(days=1))
    await message.answer(schedule_text(f"📋 Записи на {kb.fmt_date('ru', day)}:", bookings))


@router.message(Command("myid"))
async def my_id(message: Message):
    """Помогает владельцу узнать свой ID для ADMIN_IDS."""
    await message.answer(f"Ваш Telegram ID: <code>{message.from_user.id}</code>")
