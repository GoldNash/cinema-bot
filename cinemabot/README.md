# 🎬 CINEMA BOT — Полная инструкция

Красивый Telegram-бот для поиска фильмов, сериалов и аниме с доступом 24/7.

---

## ✨ Возможности

- 🎬 Поиск фильмов, сериалов, аниме через TMDB
- 🔥 Трендинг недели
- 🚨 Автоматические уведомления о новинках (каждые 6 часов)
- 💎 Донаты через Telegram Stars (⭐)
- 🏆 Топ донаторов с медалями
- 🎮 Топ задротов по времени просмотра
- 🎨 Красивое оформление с постерами

---

## 🚀 БЫСТРЫЙ СТАРТ

### Шаг 1 — Создай бота

1. Открой [@BotFather](https://t.me/BotFather) в Telegram
2. Отправь `/newbot`
3. Придумай имя (например: `Cinema RU Bot`)
4. Придумай юзернейм (например: `mycinema_ru_bot`)
5. **Скопируй токен** — он нужен в шаге 3

### Шаг 2 — Получи TMDB API ключ (БЕСПЛАТНО)

1. Зайди на [themoviedb.org](https://www.themoviedb.org/signup)
2. Зарегистрируйся
3. Иди в [Settings → API](https://www.themoviedb.org/settings/api)
4. Запроси API ключ (выбери "Developer")
5. **Скопируй API Key (v3 auth)**

### Шаг 3 — Настрой .env файл

```bash
cp .env.example .env
```

Открой `.env` и заполни:
```
BOT_TOKEN=7123456789:AAFxxxxxxxxxxxxxxxxxxxxxx
BOT_USERNAME=mycinema_ru_bot
TMDB_API_KEY=abc123def456ghi789
```

---

## 🌐 ДЕПЛОЙ 24/7 (БЕСПЛАТНО на Railway)

> Это самый простой способ — бот будет работать всегда без VS Code!

### 1. Создай аккаунт на Railway

Зайди на [railway.app](https://railway.app) → войди через GitHub

### 2. Создай репозиторий на GitHub

```bash
git init
git add .
git commit -m "Cinema Bot"
git branch -M main
git remote add origin https://github.com/ТВОЙ_НИКНЕЙМ/cinema-bot.git
git push -u origin main
```

### 3. Деплой на Railway

1. На Railway: **New Project → Deploy from GitHub repo**
2. Выбери свой репозиторий
3. Иди в **Variables** и добавь:
   - `BOT_TOKEN` = твой токен
   - `BOT_USERNAME` = юзернейм бота
   - `TMDB_API_KEY` = ключ TMDB
4. Railway сам установит зависимости и запустит бота!

✅ Бот будет доступен **24/7 бесплатно**

---

## 💻 ЛОКАЛЬНЫЙ ЗАПУСК (для теста)

```bash
# Установи Python 3.11+
pip install -r requirements.txt
cp .env.example .env
# Заполни .env своими данными
python bot.py
```

---

## 💎 Настройка донатов (Telegram Stars)

1. В @BotFather напиши `/mybots`
2. Выбери своего бота → **Bot Settings → Payments**
3. Выбери **Telegram Stars** (бесплатно, без комиссии)
4. Готово! Кнопка доната уже встроена в бота

---

## 🎌 Команды бота

| Команда | Описание |
|---------|----------|
| `/start` | Главное меню |
| `/search Название` | Поиск |
| `/trending` | Топ трендов |
| `/donate` | Задонатить |
| `/top_donors` | Топ донаторов |
| `/top_watchers` | Топ задротов |
| `/mystats` | Твоя статистика |
| `/help` | Помощь |

---

## 📁 Структура проекта

```
cinemabot/
├── bot.py              # Главный файл
├── requirements.txt    # Зависимости
├── railway.json        # Конфиг деплоя
├── Procfile           # Команда запуска
├── .env.example       # Шаблон настроек
├── database/
│   └── db.py          # База данных SQLite
├── handlers/
│   ├── start.py       # Стартовое меню
│   ├── search.py      # Поиск
│   ├── donate.py      # Донаты
│   ├── top.py         # Топы
│   └── watchtime.py   # Время просмотра
└── utils/
    ├── tmdb.py        # TMDB API
    ├── keyboards.py   # Клавиатуры
    └── scheduler.py   # Авто-уведомления
```

---

## ⚠️ Важно о просмотре

Бот даёт ссылки на **легальные сайты** для просмотра:
- 🎬 Kinobox
- 📺 HDRezka  
- 🎥 Lumex

Это безопасно и бот не заблокируют.

---

## 🆘 Помощь

Если что-то не работает:
1. Проверь правильность токена в `.env`
2. Убедись что TMDB API ключ активен
3. Смотри логи в Railway → Deployments → Logs
