# T-Invest Pro Platform

Профессиональная full-stack платформа для торговли через Т-Банк (Tinkoff Invest API) с веб-интерфейсом, модулем ML-прогнозирования и поддержкой режимов **Sandbox / Live**.

## Стек

- **Backend/API**: FastAPI, Python 3.11+, SQLAlchemy 2, Alembic, Pydantic v2
- **Frontend**: React, TypeScript, Vite, TailwindCSS, shadcn/ui (базовые компоненты), TanStack Query
- **ML-модуль**: отдельный Python-сервис (pluggable модель, baseline на scikit-learn)
- **Database**: PostgreSQL
- **Trading**: адаптер для Tinkoff Invest OpenAPI (расширяемый провайдер)
- **Infra**: Docker, docker-compose, Nginx (опционально), PWA-ready frontend

## Возможности MVP

- Переключение режима торговли: `sandbox` / `live`
- Авторизация по API-токену Т-Банка (через backend)
- Личный кабинет:
  - Баланс и портфель
  - Текущий PnL
  - Watchlist
  - История ордеров
  - Экспорт истории в CSV
- Ордера:
  - `market`, `limit`
  - `stop`, `take-profit`, `trailing`, `oco` через внутренний backend-orchestrator (фоновый мониторинг и trigger в market-исполнение)
- Trading UI:
  - Полноэкранный candlestick-chart (lightweight-charts)
  - Order book
  - Risk calculator
  - Горячие клавиши
- Аналитика:
  - График свечей (реальные candles из OpenAPI)
  - ML-панель прогноза направления (`up/down`) каждые 5 секунд + вероятность

## Архитектура

Монорепозиторий из трех приложений:

1. `backend` — FastAPI + PostgreSQL + trading orchestration
2. `frontend` — React SPA (PWA-ready) для трейдинга и аналитики
3. `ml_service` — сервис предсказаний (REST API), легко заменить модель

Поток данных:

- Frontend -> Backend: запросы кабинета, ордеров, графиков
- Backend -> T-Bank API: торговые операции и рыночные данные
- Backend -> ML Service: запрос вероятности движения цены
- Backend <-> PostgreSQL: пользователи, watchlist, ордера, метрики

## Структура проекта

```text
.
├── backend
│   ├── app
│   │   ├── api
│   │   │   ├── routes
│   │   │   └── deps.py
│   │   ├── core
│   │   ├── db
│   │   ├── ml
│   │   ├── models
│   │   ├── schemas
│   │   ├── services
│   │   ├── trading
│   │   └── main.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend
│   ├── src
│   │   ├── api
│   │   ├── components
│   │   ├── hooks
│   │   ├── pages
│   │   ├── store
│   │   └── main.tsx
│   ├── Dockerfile
│   └── package.json
├── ml_service
│   ├── app
│   │   ├── model
│   │   └── main.py
│   ├── Dockerfile
│   └── requirements.txt
├── docker-compose.yml
└── .env.example
```

## Быстрый старт

1. Скопировать env:

```bash
cp .env.example .env
```

2. Заполнить `TINKOFF_API_TOKEN` в `.env`

3. Запустить:

```bash
docker compose up --build
```

4. Применить миграции backend:

```bash
docker compose exec backend alembic upgrade head
```

5. Открыть:

- Frontend: `http://localhost:5173`
- Backend OpenAPI: `http://localhost:8000/docs`
- ML service docs: `http://localhost:8010/docs`

## Режимы торговли

- `sandbox` — безопасный тестовый режим (**по умолчанию**)
- `live` — боевой режим

Режим хранится на backend и прокидывается в trading provider.

## Безопасность

- API-токен не хранится в frontend localStorage
- Backend хранит токен в памяти с возможностью замены на Vault/Secrets Manager
- CORS ограничивается через env
- В `live` по умолчанию отключены заемные средства/маржа (`ALLOW_MARGIN_TRADING=false`)
- Перед отправкой `buy/sell` заявок backend проверяет доступный кэш и текущую позицию (без шорта при выключенной марже)

## Оркестрация сложных ордеров

- `stop`, `take-profit`, `trailing`, `oco` сохраняются как `pending_trigger`
- Фоновый воркер backend проверяет рыночную цену раз в ~2 сек
- При выполнении условия автоматически отправляется `market` ордер в провайдер Т-Банка
- Для `oco` после срабатывания одного условия второй сценарий отменяется автоматически

## ML-модуль (заменяемый)

Контракт `ml_service`:

- `POST /predict` -> `{ direction: "up" | "down", probability: float, ts: datetime }`

Для замены модели:

1. Добавить новый класс в `ml_service/app/model/`
2. Подменить загрузку модели в `predictor.py`
3. Оставить тот же JSON-контракт API

## Что дальше

- Добавить полноценную auth-схему
- Расширить стратегии риск-менеджмента и алерты (Telegram/aiogram)

