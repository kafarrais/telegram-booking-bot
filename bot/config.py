"""Настройки бота: секреты берутся из .env, бизнес-настройки — отсюда."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import time
from zoneinfo import ZoneInfo

from dotenv import load_dotenv


@dataclass(frozen=True)
class Service:
    code: str
    name: dict[str, str]  # язык -> название
    minutes: int
    price: int  # грн


# Каталог услуг. Под нового клиента меняется только этот список.
SERVICES: list[Service] = [
    Service("haircut", {"ru": "Мужская стрижка", "uk": "Чоловіча стрижка"}, 60, 500),
    Service("beard", {"ru": "Оформление бороды", "uk": "Оформлення бороди"}, 30, 300),
    Service("combo", {"ru": "Стрижка + борода", "uk": "Стрижка + борода"}, 90, 700),
    Service("kids", {"ru": "Детская стрижка", "uk": "Дитяча стрижка"}, 30, 350),
]
SERVICES_BY_CODE = {s.code: s for s in SERVICES}


@dataclass(frozen=True)
class Settings:
    bot_token: str
    admin_ids: frozenset[int]
    db_path: str = "bookings.db"
    tz: ZoneInfo = field(default_factory=lambda: ZoneInfo("Europe/Kyiv"))
    open_time: time = time(10, 0)
    close_time: time = time(20, 0)
    slot_step_min: int = 30
    days_ahead: int = 14
    days_off: frozenset[int] = frozenset({6})  # 0 = понедельник, 6 = воскресенье
    remind_before_min: int = 120
    business_name: str = "Barbershop «Lezvie»"
    address: str = "ул. Примерная, 1"
    phone: str = "+380 00 000 00 00"


def load_settings() -> Settings:
    load_dotenv()
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("Не задан BOT_TOKEN. Скопируйте .env.example в .env и вставьте токен от @BotFather.")
    admins = frozenset(
        int(x) for x in os.getenv("ADMIN_IDS", "").replace(" ", "").split(",") if x
    )
    return Settings(
        bot_token=token,
        admin_ids=admins,
        db_path=os.getenv("DB_PATH", "bookings.db"),
        tz=ZoneInfo(os.getenv("TIMEZONE", "Europe/Kyiv")),
    )
