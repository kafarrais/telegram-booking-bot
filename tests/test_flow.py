"""Полный сценарий клиента без настоящего Telegram.

Бот получает «апдейты» как от Telegram, а все его ответы перехватывает
FakeSession — так проверяется весь путь: /start → язык → услуга → дата →
время → имя → телефон → подтверждение → уведомление владельцу.
"""

from __future__ import annotations

import itertools
from datetime import datetime, timezone

import pytest
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.base import BaseSession
from aiogram.methods import AnswerCallbackQuery, DeleteMessage, TelegramMethod
from aiogram.types import CallbackQuery, Chat, Contact, InlineKeyboardMarkup, Message, Update, User

from bot.config import Settings
from bot.db import Database
from bot.handlers import router
from bot.main import LangMiddleware

CLIENT = User(id=111, is_bot=False, first_name="Ivan", username="ivan")
ADMIN_ID = 999
_ids = itertools.count(1)


class FakeSession(BaseSession):
    def __init__(self):
        super().__init__()
        self.sent: list[TelegramMethod] = []

    async def make_request(self, bot, method, timeout=None):
        self.sent.append(method)
        if isinstance(method, (AnswerCallbackQuery, DeleteMessage)):
            return True
        chat_id = getattr(method, "chat_id", None) or CLIENT.id
        return Message(
            message_id=next(_ids), date=datetime.now(timezone.utc),
            chat=Chat(id=chat_id, type="private"), text=getattr(method, "text", None) or "",
            reply_markup=markup if isinstance(markup := getattr(method, "reply_markup", None), InlineKeyboardMarkup) else None,
        )

    async def stream_content(self, *args, **kwargs):  # не используется
        raise NotImplementedError

    async def close(self):
        pass

    def last(self, chat_id: int = CLIENT.id):
        return next(m for m in reversed(self.sent) if getattr(m, "chat_id", None) == chat_id
                    and getattr(m, "text", None) is not None)


@pytest.fixture
async def env(tmp_path):
    settings = Settings(bot_token="42:TEST", admin_ids=frozenset({ADMIN_ID}), db_path=str(tmp_path / "t.db"))
    db = Database(settings.db_path)
    await db.init()
    session = FakeSession()
    bot = Bot(settings.bot_token, session=session, default=DefaultBotProperties(parse_mode="HTML"))
    router._parent_router = None  # роутер можно подключать заново в каждом тесте
    dp = Dispatcher(db=db, settings=settings)
    dp.message.outer_middleware(LangMiddleware(db))
    dp.callback_query.outer_middleware(LangMiddleware(db))
    dp.include_router(router)
    return dp, bot, session, db


def _message(text=None, contact=None) -> Update:
    return Update(update_id=next(_ids), message=Message(
        message_id=next(_ids), date=datetime.now(timezone.utc), chat=Chat(id=CLIENT.id, type="private"),
        from_user=CLIENT, text=text, contact=contact))


def _click(data: str) -> Update:
    return Update(update_id=next(_ids), callback_query=CallbackQuery(
        id=str(next(_ids)), from_user=CLIENT, chat_instance="x", data=data,
        message=Message(message_id=next(_ids), date=datetime.now(timezone.utc),
                        chat=Chat(id=CLIENT.id, type="private"), text="...")))


def buttons(method) -> list:
    return [b for row in method.reply_markup.inline_keyboard for b in row]


async def test_full_booking_flow(env):
    dp, bot, session, db = env
    send = lambda upd: dp.feed_update(bot, upd)  # noqa: E731

    await send(_message("/start"))
    assert "Choose language" in session.last().text

    await send(_click("lang:ru"))
    assert "Здравствуйте" in session.last().text

    await send(_message("📅 Записаться"))
    services_msg = session.last()
    assert "Выберите услугу" in services_msg.text
    assert any("Мужская стрижка" in b.text for b in buttons(services_msg))

    await send(_click("svc:haircut"))
    dates_msg = session.last()
    first_date = next(b for b in buttons(dates_msg) if b.callback_data.startswith("date:"))

    await send(_click(first_date.callback_data))
    times_msg = session.last()
    assert "Выберите время" in times_msg.text
    first_time = next(b for b in buttons(times_msg) if b.callback_data.startswith("time:"))

    await send(_click(first_time.callback_data))
    assert "Как вас зовут" in session.last().text
    chosen = [m for m in session.sent if type(m).__name__ == "EditMessageText"][-1]
    assert first_time.text in chosen.text and "✅" in chosen.text  # выбор виден в истории

    await send(_message("Я — Ivan"))
    assert "номер телефона" in session.last().text

    await send(_message("12345"))
    assert "не номер телефона" in session.last().text

    await send(_message(contact=Contact(phone_number="380671234567", first_name="Ivan", user_id=CLIENT.id)))
    confirm_msg = session.last()
    assert "Проверьте запись" in confirm_msg.text and "+380671234567" in confirm_msg.text

    await send(_click("nav:confirm"))
    assert "Вы записаны" in session.last().text
    assert "Новая запись" in session.last(ADMIN_ID).text

    # запись появилась в «Мои записи», и её можно отменить
    await send(_message("📋 Мои записи"))
    my_msg = session.last()
    assert first_time.text in my_msg.text
    cancel_btn = buttons(my_msg)[0]

    await send(_click(cancel_btn.callback_data))
    assert "отменена" in session.last().text
    assert "Отмена записи" in session.last(ADMIN_ID).text


async def test_english_interface(env):
    dp, bot, session, db = env
    await dp.feed_update(bot, _message("/start"))
    await dp.feed_update(bot, _click("lang:en"))
    assert "Hello" in session.last().text
    await dp.feed_update(bot, _message("📅 Book"))
    assert "Choose a service" in session.last().text
    assert "Men's haircut" in buttons(session.last())[0].text


async def test_removed_language_asks_again(env):
    dp, bot, session, db = env
    await db.set_lang(CLIENT.id, "uk")  # язык, которого больше нет
    await dp.feed_update(bot, _message("/start"))
    assert "Choose language" in session.last().text


async def test_admin_commands_only_for_admin(env):
    dp, bot, session, db = env
    before = len(session.sent)
    await dp.feed_update(bot, _message("/today"))
    assert len(session.sent) == before  # клиенту команда ничего не показывает
