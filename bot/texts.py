"""Все тексты бота на двух языках. Добавить язык = добавить ещё один словарь."""

from __future__ import annotations

TEXTS: dict[str, dict[str, str]] = {
    "ru": {
        "choose_lang": "Choose language / Выберите язык:",
        "welcome": "Здравствуйте! Я бот {business}.\nЗдесь можно записаться на услугу за минуту.",
        "btn_book": "📅 Записаться",
        "btn_my": "📋 Мои записи",
        "btn_info": "ℹ️ Контакты",
        "btn_lang": "🌐 Язык",
        "choose_service": "Выберите услугу:",
        "service_line": "{name} — {minutes} мин, {price} грн",
        "choose_date": "Услуга: <b>{service}</b>\nВыберите дату:",
        "choose_time": "Услуга: <b>{service}</b>\nДата: <b>{date}</b>\nВыберите время:",
        "no_slots": "На эту дату свободного времени нет, выберите другую.",
        "back": "« Назад",
        "ask_name": "Как вас зовут?",
        "btn_use_name": "Я — {name}",
        "ask_phone": "Отправьте номер телефона кнопкой ниже или напишите его.",
        "btn_send_phone": "📱 Отправить номер",
        "bad_phone": "Похоже, это не номер телефона. Пример: +380 67 123 45 67",
        "confirm": (
            "Проверьте запись:\n\n"
            "💈 {service}\n📅 {date}, {time}\n⏱ {minutes} мин\n💵 {price} грн\n"
            "👤 {name}\n📱 {phone}"
        ),
        "btn_confirm": "✅ Подтвердить",
        "btn_cancel": "✖️ Отмена",
        "booked": "Готово! Вы записаны ✅\nНапомню за 2 часа до визита.",
        "chosen": "💈 {service}\n📅 {date}, {time} ✅",
        "slot_taken": "Увы, это время только что заняли. Выберите другое.",
        "aborted": "Запись отменена.",
        "my_empty": "У вас нет предстоящих записей.",
        "my_title": "Ваши записи:",
        "my_line": "📅 {date}, {time} — {service}",
        "btn_cancel_booking": "Отменить {date} {time}",
        "cancelled": "Запись на {date}, {time} отменена.",
        "cancel_failed": "Эту запись уже нельзя отменить.",
        "info": "<b>{business}</b>\n📍 {address}\n📞 {phone}\n🕙 Пн–Сб {open}–{close}",
        "reminder": "Напоминаем: сегодня в {time} у вас {service}. Ждём вас! 💈",
        "weekdays": "Пн,Вт,Ср,Чт,Пт,Сб,Вс",
    },
    "en": {
        "choose_lang": "Choose language / Выберите язык:",
        "welcome": "Hello! I am the {business} bot.\nYou can book a service here in a minute.",
        "btn_book": "📅 Book",
        "btn_my": "📋 My bookings",
        "btn_info": "ℹ️ Contacts",
        "btn_lang": "🌐 Language",
        "choose_service": "Choose a service:",
        "service_line": "{name} — {minutes} min, {price} UAH",
        "choose_date": "Service: <b>{service}</b>\nChoose a date:",
        "choose_time": "Service: <b>{service}</b>\nDate: <b>{date}</b>\nChoose a time:",
        "no_slots": "No free time on this date, please choose another one.",
        "back": "« Back",
        "ask_name": "What is your name?",
        "btn_use_name": "I am {name}",
        "ask_phone": "Send your phone number with the button below or type it.",
        "btn_send_phone": "📱 Send my number",
        "bad_phone": "That does not look like a phone number. Example: +380 67 123 45 67",
        "confirm": (
            "Please check your booking:\n\n"
            "💈 {service}\n📅 {date}, {time}\n⏱ {minutes} min\n💵 {price} UAH\n"
            "👤 {name}\n📱 {phone}"
        ),
        "btn_confirm": "✅ Confirm",
        "btn_cancel": "✖️ Cancel",
        "booked": "Done! You are booked ✅\nI will remind you 2 hours before the visit.",
        "chosen": "💈 {service}\n📅 {date}, {time} ✅",
        "slot_taken": "Sorry, this time has just been taken. Please choose another one.",
        "aborted": "Booking cancelled.",
        "my_empty": "You have no upcoming bookings.",
        "my_title": "Your bookings:",
        "my_line": "📅 {date}, {time} — {service}",
        "btn_cancel_booking": "Cancel {date} {time}",
        "cancelled": "Your booking for {date}, {time} is cancelled.",
        "cancel_failed": "This booking can no longer be cancelled.",
        "info": "<b>{business}</b>\n📍 {address}\n📞 {phone}\n🕙 Mon–Sat {open}–{close}",
        "reminder": "Reminder: today at {time} you have {service}. See you soon! 💈",
        "weekdays": "Mon,Tue,Wed,Thu,Fri,Sat,Sun",
    },
}

LANGS = {"en": "🇬🇧 English", "ru": "🇷🇺 Русский"}


def t(lang: str, key: str, **kwargs) -> str:
    text = TEXTS.get(lang, TEXTS["ru"])[key]
    return text.format(**kwargs) if kwargs else text


def all_variants(key: str) -> set[str]:
    """Текст кнопки на всех языках — чтобы ловить нажатие независимо от языка."""
    return {texts[key] for texts in TEXTS.values()}


def weekday(lang: str, index: int) -> str:
    return t(lang, "weekdays").split(",")[index]
