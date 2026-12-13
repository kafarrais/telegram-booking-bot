# Telegram Booking Bot

**A Telegram bot that books clients for a service business (barbershop, beauty salon, tutor, clinic): service → date → free time → contacts → confirmation, with owner notifications and reminders.**

🇷🇺 [На русском ниже](#на-русском)

## Features

- **Step-by-step booking**: service → date → time → name → phone → confirmation
- **Only free time is offered**: the bot accounts for service length, working hours, days off and existing bookings
- **No double bookings**: the availability check and the insert run in one database transaction
- **Owner notifications** for every new booking and cancellation
- **Reminder** to the client 2 hours before the visit
- **"My bookings"**: clients see their upcoming visits and can cancel them
- **Owner commands**: `/today` and `/tomorrow` show the schedule
- **Two interface languages** (English and Russian). Adding a language means adding one dictionary
- Phone number in one tap (Telegram's "share contact" button) or typed by hand, with validation

## Screenshots

| Choosing a language | Choosing a service | Booking confirmation |
|---|---|---|
| ![Language](docs/1-language.png) | ![Services](docs/2-services.png) | ![Confirmation](docs/3-confirm.png) |

## Client flow

```
/start → 🇷🇺 Русский
📅 Записаться
  → Мужская стрижка — 60 мин, 500 грн
  → 16.12 (Ср)
  → 14:30
  → Я — Ivan
  → 📱 Отправить номер
  → ✅ Подтвердить
Готово! Вы записаны ✅   (the owner gets: 🆕 Новая запись #12 ...)
```

## Quick start

1. Create a bot in Telegram with [@BotFather](https://t.me/BotFather) (`/newbot`) and copy the token.
2. Install and configure:

```bash
pip install -r requirements.txt
cp .env.example .env        # paste BOT_TOKEN into .env
python -m bot.main
```

3. Send `/myid` to your bot, put that number into `ADMIN_IDS` in `.env` and restart. You will now get the notifications and the `/today` and `/tomorrow` commands.

## Adapting it for a client

Everything business-specific lives in `bot/config.py`: the list of services (name, duration, price), working hours, days off, slot step, how many days ahead clients can book, the reminder time, the name, the address and the phone. All texts are in `bot/texts.py`.

## Tests

```bash
python -m pytest -q
```

`tests/test_flow.py` runs a full client conversation against a fake Telegram, from `/start` to confirmation and cancellation, so the whole bot is tested without network access.

## Project structure

```
bot/main.py       # entry point, language middleware, reminder loop
bot/handlers.py   # conversation logic (aiogram FSM) and owner commands
bot/keyboards.py  # buttons
bot/slots.py      # free-time calculation (pure functions)
bot/db.py         # SQLite storage
bot/texts.py      # EN / RU texts
bot/config.py     # services and business settings
tests/            # unit tests and an end-to-end conversation test
```

**Tech:** Python, aiogram 3 (FSM, callback data, middleware), SQLite (aiosqlite), pytest

---

## На русском

**Telegram-бот для записи клиентов в сферу услуг (барбершоп, салон красоты, репетитор, клиника): услуга → дата → свободное время → контакты → подтверждение. Владелец получает уведомления, клиенты — напоминания.**

### Скриншоты

См. [Screenshots](#screenshots) выше.

### Возможности

- **Пошаговая запись**: услуга → дата → время → имя → телефон → подтверждение
- **Показывается только свободное время**: учитываются длительность услуги, часы работы, выходные и уже существующие записи
- **Двойная запись невозможна**: проверка и сохранение идут в одной транзакции базы данных
- **Уведомления владельцу** о каждой новой записи и отмене
- **Напоминание клиенту** за 2 часа до визита
- **«Мои записи»**: клиент видит свои визиты и может их отменить
- **Команды владельца**: `/today` и `/tomorrow` показывают расписание
- **Два языка интерфейса** (английский и русский)
- Телефон отправляется одной кнопкой или вводится вручную, с проверкой формата

### Запуск

1. Создайте бота у [@BotFather](https://t.me/BotFather) командой `/newbot` и скопируйте токен.
2. Установите и настройте:

```bash
pip install -r requirements.txt
cp .env.example .env        # вставьте BOT_TOKEN в .env
python -m bot.main
```

3. Отправьте боту `/myid`, впишите полученное число в `ADMIN_IDS` в файле `.env` и перезапустите бота. После этого вам будут приходить уведомления и заработают команды `/today` и `/tomorrow`.

### Настройка под клиента

Всё, что касается конкретного бизнеса, находится в `bot/config.py`: услуги (название, длительность, цена), часы работы, выходные, шаг времени, на сколько дней вперёд можно записаться, время напоминания, название, адрес и телефон. Все тексты лежат в `bot/texts.py`.

Название, адрес и телефон в примере вымышленные.
