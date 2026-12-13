"""Точка входа: python -m bot.main"""

from __future__ import annotations

import asyncio
import logging

from aiogram import BaseMiddleware, Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand

from .config import SERVICES_BY_CODE, load_settings, Settings
from .db import Database
from .handlers import local_now, router
from .texts import TEXTS, t


class LangMiddleware(BaseMiddleware):
    """Подставляет язык пользователя в каждый обработчик (аргумент lang)."""

    def __init__(self, db: Database):
        self.db = db

    async def __call__(self, handler, event, data):
        user = data.get("event_from_user")
        lang = await self.db.get_lang(user.id) if user else None
        if lang not in TEXTS:  # например, язык, который убрали из бота
            lang = None
        # /start сам решает, что делать без языка; остальным нужен язык по умолчанию
        is_start = (getattr(event, "text", None) or "").startswith("/start")
        data["lang"] = lang if lang or is_start else "ru"
        return await handler(event, data)


async def reminder_loop(bot: Bot, db: Database, settings: Settings) -> None:
    """Раз в минуту проверяет, кому пора напомнить о визите."""
    while True:
        try:
            for b in await db.due_reminders(local_now(settings), settings.remind_before_min):
                lang = await db.get_lang(b.user_id)
                lang = lang if lang in TEXTS else "ru"
                service = SERVICES_BY_CODE[b.service_code].name[lang]
                try:
                    await bot.send_message(b.user_id, t(lang, "reminder", time=f"{b.start_at:%H:%M}", service=service))
                finally:
                    await db.mark_reminded(b.id)
        except Exception:
            logging.exception("Reminder loop error")
        await asyncio.sleep(60)


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    settings = load_settings()
    db = Database(settings.db_path)
    await db.init()

    bot = Bot(settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(db=db, settings=settings)  # db и settings попадут в обработчики
    dp.message.outer_middleware(LangMiddleware(db))
    dp.callback_query.outer_middleware(LangMiddleware(db))
    dp.include_router(router)

    await bot.set_my_commands([BotCommand(command="start", description="Меню / Меню")])
    reminders = asyncio.create_task(reminder_loop(bot, db, settings))
    try:
        await dp.start_polling(bot)
    finally:
        reminders.cancel()


if __name__ == "__main__":
    asyncio.run(main())
