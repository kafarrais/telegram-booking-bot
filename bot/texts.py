"""Все тексты бота на двух языках. Добавить язык = добавить ещё один словарь."""

from __future__ import annotations

TEXTS: dict[str, dict[str, str]] = {
    "ru": {
        "choose_lang": "Выберите язык / Оберіть мову:",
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
        "booked": "Готово! Вы записаны ✅\n\n💈 {service}\n📅 {date}, {time}\n\nНапомню за 2 часа до визита.",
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
    "uk": {
        "choose_lang": "Выберите язык / Оберіть мову:",
        "welcome": "Вітаю! Я бот {business}.\nТут можна записатися на послугу за хвилину.",
        "btn_book": "📅 Записатися",
        "btn_my": "📋 Мої записи",
        "btn_info": "ℹ️ Контакти",
        "btn_lang": "🌐 Мова",
        "choose_service": "Оберіть послугу:",
        "service_line": "{name} — {minutes} хв, {price} грн",
        "choose_date": "Послуга: <b>{service}</b>\nОберіть дату:",
        "choose_time": "Послуга: <b>{service}</b>\nДата: <b>{date}</b>\nОберіть час:",
        "no_slots": "На цю дату вільного часу немає, оберіть іншу.",
        "back": "« Назад",
        "ask_name": "Як вас звати?",
        "btn_use_name": "Я — {name}",
        "ask_phone": "Надішліть номер телефону кнопкою нижче або напишіть його.",
        "btn_send_phone": "📱 Надіслати номер",
        "bad_phone": "Схоже, це не номер телефону. Приклад: +380 67 123 45 67",
        "confirm": (
            "Перевірте запис:\n\n"
            "💈 {service}\n📅 {date}, {time}\n⏱ {minutes} хв\n💵 {price} грн\n"
            "👤 {name}\n📱 {phone}"
        ),
        "btn_confirm": "✅ Підтвердити",
        "btn_cancel": "✖️ Скасувати",
        "booked": "Готово! Вас записано ✅\n\n💈 {service}\n📅 {date}, {time}\n\nНагадаю за 2 години до візиту.",
        "slot_taken": "На жаль, цей час щойно зайняли. Оберіть інший.",
        "aborted": "Запис скасовано.",
        "my_empty": "У вас немає майбутніх записів.",
        "my_title": "Ваші записи:",
        "my_line": "📅 {date}, {time} — {service}",
        "btn_cancel_booking": "Скасувати {date} {time}",
        "cancelled": "Запис на {date}, {time} скасовано.",
        "cancel_failed": "Цей запис уже не можна скасувати.",
        "info": "<b>{business}</b>\n📍 {address}\n📞 {phone}\n🕙 Пн–Сб {open}–{close}",
        "reminder": "Нагадуємо: сьогодні о {time} у вас {service}. Чекаємо на вас! 💈",
        "weekdays": "Пн,Вт,Ср,Чт,Пт,Сб,Нд",
    },
}

LANGS = {"ru": "🇷🇺 Русский", "uk": "🇺🇦 Українська"}


def t(lang: str, key: str, **kwargs) -> str:
    text = TEXTS.get(lang, TEXTS["ru"])[key]
    return text.format(**kwargs) if kwargs else text


def all_variants(key: str) -> set[str]:
    """Текст кнопки на всех языках — чтобы ловить нажатие независимо от языка."""
    return {texts[key] for texts in TEXTS.values()}


def weekday(lang: str, index: int) -> str:
    return t(lang, "weekdays").split(",")[index]
