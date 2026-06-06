# 🎮 Game Store — интернет-магазин видеоигр

Современное web-приложение интернет-магазина видеоигр, разработанное в рамках ВКР по теме  
**«Разработка web-приложения магазина видеоигр»**.

Проект реализует клиент-серверную систему с каталогом игр, корзиной, избранным, заказами, отзывами, личным кабинетом и административной панелью.

---

## ✨ Возможности

### Для гостя

- просмотр главной страницы;
- просмотр каталога видеоигр;
- поиск игр по названию;
- фильтрация и сортировка каталога;
- просмотр подробной карточки игры;
- регистрация и авторизация.

### Для пользователя

- добавление игр в корзину;
- удаление игр из корзины;
- оформление заказа;
- просмотр истории заказов;
- добавление игр в избранное;
- удаление игр из избранного;
- создание, редактирование и удаление отзывов;
- просмотр и редактирование профиля.

### Для администратора

- управление играми;
- управление жанрами и платформами;
- управление пользователями;
- просмотр и обработка заказов;
- модерация отзывов;
- управление промокодами и заявками на пополнение баланса;
- просмотр базовой статистики магазина.

---

## 🧩 Технологический стек

### Backend

- **Python**
- **FastAPI**
- **SQLAlchemy**
- **PostgreSQL**
- **Alembic**
- **Pydantic**
- **JWT-аутентификация**
- **uv**
- **Uvicorn**

### Frontend

- **Vue 3**
- **Options API**
- **Vue Router**
- **Pinia**
- **Axios**
- **Vite**
- **CSS variables**
- адаптивная верстка;
- светлая и темная тема.

### Инфраструктура

- **Docker**
- **Docker Compose**
- **Nginx** для production-сборки frontend.

---

## 🏗 Архитектура

Проект построен на клиент-серверной архитектуре.

```text
Пользователь
    ↓
Frontend: Vue 3
    ↓ HTTP / JSON
Backend: FastAPI
    ↓ SQLAlchemy ORM
PostgreSQL
```

Backend реализован по слоистому принципу:

```text
api            HTTP-роутеры FastAPI
services       бизнес-логика приложения
repositories   работа с базой данных
models         SQLAlchemy-модели
schemas        Pydantic-схемы
dependencies   зависимости FastAPI и проверка доступа
core           настройки и безопасность
db             подключение к БД, миграции, seed-данные
```

---

## 📁 Структура проекта

```text
project/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── core/
│   │   ├── db/
│   │   ├── dependencies/
│   │   ├── exceptions/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── utils/
│   │   └── main.py
│   ├── alembic/
│   ├── alembic.ini
│   ├── Dockerfile
│   └── README.md
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── layouts/
│   │   ├── pages/
│   │   │   └── admin/
│   │   ├── router/
│   │   ├── store/
│   │   ├── styles/
│   │   ├── utils/
│   │   ├── App.vue
│   │   └── main.js
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   └── vite.config.js
│
└── docker-compose.yml
```

---

## 🗄 Основные сущности базы данных

- `users` — пользователи системы;
- `games` — видеоигры;
- `genres` — жанры;
- `platforms` — игровые платформы;
- `developers` — разработчики;
- `publishers` — издатели;
- `game_genres` — связь игр и жанров;
- `game_platforms` — связь игр и платформ;
- `game_screenshots` — скриншоты игр;
- `cart_items` — корзина пользователя;
- `favorites` — избранные игры;
- `orders` — заказы;
- `order_items` — позиции заказа;
- `reviews` — отзывы;
- `promo_codes` — промокоды;
- `promo_code_redemptions` — история применения промокодов;
- `top_up_requests` — заявки на пополнение баланса.

---

## 🔐 Авторизация и роли

В приложении используются JWT-токены.

После успешного входа backend возвращает access token. Frontend передает его в заголовке:

```http
Authorization: Bearer <token>
```

Роли пользователей:

| Роль | Возможности |
|---|---|
| `guest` | просмотр публичных страниц |
| `user` | корзина, заказы, избранное, отзывы, профиль |
| `admin` | управление каталогом, заказами, пользователями и отзывами |

Проверка доступа выполняется как на frontend через guards маршрутизатора, так и на backend через зависимости FastAPI.

---

## 🚀 Быстрый запуск через Docker Compose

Склонируйте репозиторий:

```bash
git clone <repository-url>
cd <project-folder>
```

Создайте файлы окружения на основе примеров:

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

Запустите проект:

```bash
docker compose up --build
```

После запуска будут доступны:

- frontend: `http://localhost:5173` или адрес, указанный в `docker-compose.yml`;
- backend API: `http://localhost:8000`;
- Swagger UI: `http://localhost:8000/docs`;
- PostgreSQL: порт из конфигурации Docker Compose.

---

## ⚙️ Локальный запуск backend

Перейдите в каталог backend:

```bash
cd backend
```

Установите зависимости:

```bash
uv sync
```

Примените миграции:

```bash
uv run alembic upgrade head
```

При необходимости заполните базу тестовыми данными:

```bash
uv run python -m app.db.seed
```

Запустите сервер разработки:

```bash
uv run uvicorn app.main:app --reload
```

Backend будет доступен по адресу:

```text
http://localhost:8000
```

---

## 🖥 Локальный запуск frontend

Перейдите в каталог frontend:

```bash
cd frontend
```

Установите зависимости:

```bash
npm install
```

Запустите dev-сервер:

```bash
npm run dev
```

Frontend будет доступен по адресу:

```text
http://localhost:5173
```

---

## 🔌 Основные API endpoints

### Auth

```http
POST /api/auth/register
POST /api/auth/login
GET  /api/auth/me
POST /api/auth/logout
```

### Games

```http
GET    /api/games
GET    /api/games/{slug}
POST   /api/admin/games
PATCH  /api/admin/games/{id}
DELETE /api/admin/games/{id}
```

### Cart

```http
GET    /api/cart
POST   /api/cart/items
DELETE /api/cart/items/{game_id}
DELETE /api/cart
```

### Favorites

```http
GET    /api/favorites
POST   /api/favorites/{game_id}
DELETE /api/favorites/{game_id}
```

### Orders

```http
GET   /api/orders
POST  /api/orders
GET   /api/orders/{id}
GET   /api/admin/orders
PATCH /api/admin/orders/{id}/status
```

### Reviews

```http
GET    /api/games/{game_id}/reviews
POST   /api/games/{game_id}/reviews
PATCH  /api/reviews/{id}
DELETE /api/reviews/{id}
DELETE /api/admin/reviews/{id}
```

---

## 🎨 Интерфейс

Frontend поддерживает:

- адаптивный дизайн;
- темную и светлую тему;
- карточки игр;
- фильтры каталога;
- состояния загрузки;
- пустые состояния;
- обработку ошибок;
- уведомления о действиях пользователя;
- отдельный интерфейс администратора.

---

## 🧪 Проверенные сценарии

В рамках тестирования проверялись:

- регистрация пользователя;
- авторизация;
- просмотр каталога;
- поиск, фильтрация и сортировка игр;
- просмотр карточки игры;
- добавление игры в корзину;
- оформление заказа;
- просмотр истории заказов;
- добавление игры в избранное;
- создание и удаление отзыва;
- доступ к административной панели;
- создание и редактирование игры администратором;
- изменение статуса заказа;
- защита закрытых маршрутов.

---

## 🛣 Roadmap

План дальнейшего развития проекта:

- подключение реальной платежной системы;
- улучшение рекомендательной системы;
- расширенная аналитика продаж;
- email-уведомления о заказах;
- система промоакций и скидочных кампаний;
- PWA-версия для мобильных устройств;
- кэширование популярных запросов;
- интеграция с внешними игровыми каталогами;
- поддержка цифровых ключей и библиотеки пользователя.

---

## 👨‍🎓 Автор

**Виноградский Иван Михайлович**  
Группа: **ИВТ-401**  
Направление подготовки: **09.03.01 Информатика и вычислительная техника**

Научный руководитель: **Яковлев А.В., кандидат технических наук**

---

## 📄 Лицензия

Проект разработан в учебных целях в рамках выпускной квалификационной работы.
