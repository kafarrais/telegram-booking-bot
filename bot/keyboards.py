"""Клавиатуры: reply-кнопки внизу экрана и inline-кнопки под сообщениями."""

from __future__ import annotations

from datetime import date, datetime

from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from .config import SERVICES
from .texts import LANGS, t, weekday


# Данные, которые кнопка передаёт боту при нажатии
class LangCb(CallbackData, prefix="lang"):
    code: str


class ServiceCb(CallbackData, prefix="svc"):
    code: str


class DateCb(CallbackData, prefix="date"):
    day: str  # YYYYMMDD


class TimeCb(CallbackData, prefix="time"):
    hhmm: str


class NavCb(CallbackData, prefix="nav"):
    action: str  # services | dates | confirm | abort


class CancelCb(CallbackData, prefix="cancel"):
    booking_id: int


def fmt_date(lang: str, d: date) -> str:
    return f"{d:%d.%m} ({weekday(lang, d.weekday())})"


def main_menu(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "btn_book"))],
            [KeyboardButton(text=t(lang, "btn_my")), KeyboardButton(text=t(lang, "btn_info"))],
            [KeyboardButton(text=t(lang, "btn_lang"))],
        ],
        resize_keyboard=True,
    )


def languages() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for code, title in LANGS.items():
        kb.button(text=title, callback_data=LangCb(code=code))
    return kb.as_markup()


def services(lang: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for s in SERVICES:
        kb.button(
            text=t(lang, "service_line", name=s.name[lang], minutes=s.minutes, price=s.price),
            callback_data=ServiceCb(code=s.code),
        )
    kb.adjust(1)
    return kb.as_markup()


def dates(lang: str, days: list[date]) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for d in days:
        kb.button(text=fmt_date(lang, d), callback_data=DateCb(day=f"{d:%Y%m%d}"))
    kb.adjust(3)
    kb.row(*InlineKeyboardBuilder().button(text=t(lang, "back"), callback_data=NavCb(action="services")).buttons)
    return kb.as_markup()


def times(lang: str, slots: list[datetime]) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for s in slots:
        kb.button(text=f"{s:%H:%M}", callback_data=TimeCb(hhmm=f"{s:%H%M}"))
    kb.adjust(4)
    kb.row(*InlineKeyboardBuilder().button(text=t(lang, "back"), callback_data=NavCb(action="dates")).buttons)
    return kb.as_markup()


def ask_name(lang: str, telegram_name: str | None) -> ReplyKeyboardMarkup:
    rows = []
    if telegram_name:
        rows.append([KeyboardButton(text=t(lang, "btn_use_name", name=telegram_name))])
    rows.append([KeyboardButton(text=t(lang, "btn_cancel"))])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True, one_time_keyboard=True)


def ask_phone(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "btn_send_phone"), request_contact=True)],
            [KeyboardButton(text=t(lang, "btn_cancel"))],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def confirm(lang: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text=t(lang, "btn_confirm"), callback_data=NavCb(action="confirm"))
    kb.button(text=t(lang, "btn_cancel"), callback_data=NavCb(action="abort"))
    return kb.as_markup()


def my_bookings(lang: str, items: list[tuple[int, datetime]]) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for booking_id, start in items:
        kb.button(
            text=t(lang, "btn_cancel_booking", date=f"{start:%d.%m}", time=f"{start:%H:%M}"),
            callback_data=CancelCb(booking_id=booking_id),
        )
    kb.adjust(1)
    return kb.as_markup()
