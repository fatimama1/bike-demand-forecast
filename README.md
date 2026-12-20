# Bike Demand Forecast

Учебный проект прогноза почасового спроса на велосипеды на историческом UCI Bike Sharing Dataset (Вашингтон, 2011–2012). Python pipeline читает признаки из PostgreSQL, загружает сохранённую CatBoost-модель, рассчитывает 24 значения на дату и записывает их в PostgreSQL. Airflow DAG доступен для ручного запуска.

## Возможности

- Загрузка и хранение исторических почасовых данных.
- Подготовка признаков для даты с лагом спроса за неделю.
- Загрузка модели CatBoost из `models/` и генерация прогноза.
- Идемпотентная запись результатов через PostgreSQL UPSERT.
- Ручной запуск orchestration через Apache Airflow.

## Архитектура

```mermaid
flowchart LR
  CSV[UCI hour.csv] --> Loader[src/load_data.py]
  Loader --> DB[(PostgreSQL bike_demand)]
  Airflow[Airflow DAG] --> Main[src/main.py]
  Main --> Prep[src/prepare_data.py]
  DB --> Prep
  Prep --> Predict[src/predict.py]
  Model[CatBoost .cbm + features.json] --> Predict
  Predict --> Save[src/save_predictions.py]
  Save --> Results[(bike_predictions)]
```

Стек: Python 3.12–3.13, Pandas, CatBoost, SQLAlchemy 2, psycopg 3, Alembic, Pydantic Settings, PostgreSQL 17, Docker Compose, Apache Airflow 3.4.1.

## Структура

- `src/` — загрузка данных, pipeline, признаки, предсказание, ORM, настройки.
- `dags/` — Airflow DAG.
- `models/` — бинарная модель и список признаков.
- `alembic/` — миграции схемы.
- `docker/` — инициализационный SQL для Airflow DB.
- `notebooks/` — исследовательский ноутбук и артефакты CatBoost.
- `data/raw/` — архив, CSV-файлы датасета и описание.

## Pipeline

```mermaid
sequenceDiagram
  participant A as Airflow/Python
  participant P as prepare_features
  participant DB as PostgreSQL
  participant M as CatBoost
  A->>P: target_date
  P->>DB: запрос даты и даты - 7 дней
  DB-->>P: до 48 строк
  P->>P: проверки 24+24, lag_168
  P-->>M: DataFrame признаков
  M-->>A: 24 округлённых прогноза
  A->>DB: UPSERT bike_predictions
  A->>DB: commit
```

`prepare_features` выбирает 13 признаков: `season, yr, mnth, hr, holiday, weekday, workingday, weathersit, temp, atemp, hum, windspeed, lag_168`. Последний — фактический `cnt` того же часа семь дней назад. Поэтому это исторический backtest: погодные признаки целевой даты тоже взяты из исторической таблицы, а не получены прогнозом погоды. Предсказания округляются и ограничиваются снизу нулём.

Известные метрики: MAE 39.74, RMSE 63.45, R² 0.8764, best_iteration 1999. Они приведены как имеющиеся результаты; README не пересчитывает их. UCI датасет содержит 17 379 почасовых наблюдений за 2011–2012 годы.

## База и идемпотентность

`bike_demand` хранит признаки/факт, PK `timestamp`. `bike_predictions` хранит дату, час (0–23), прогноз, модель и `created_at`; составной PK `(prediction_date, prediction_hour)` и CHECK ограничения. `save_predictions` использует `INSERT ... ON CONFLICT DO UPDATE`, обновляя прогноз и имя модели. Повторный запуск для той же даты не создаёт дубликаты; `created_at` при конфликте не обновляется. Транзакция pipeline коммитится после сохранения.

## Локальный запуск

Нужны Python 3.12+, Poetry и PostgreSQL. Задайте `DATABASE_URL` (например, `postgresql+psycopg://<user>:<password>@localhost:5432/bike_demand`) в `.env`, не коммитьте его. Установите зависимости `poetry install`. Миграции: `poetry run alembic upgrade head`. Загрузчик читает `data/raw/hour.csv` (файл присутствует в репозитории). Затем `poetry run python -m src.load_data`. Запуск pipeline: `poetry run python -m src.main`; текущая точка входа жёстко задаёт `2012-12-01`.

## Docker Compose

`docker compose up --build -d` поднимает PostgreSQL и компоненты Airflow. Compose создаёт именованные volumes `postgres_data` и `airflow_logs`; инициализационный SQL создаёт отдельную БД Airflow. Приложение обращается к `bike_demand`, Airflow metadata — к `airflow`, внутри сети хост БД называется `postgres`. Учётные данные в compose предназначены только для локального примера.

Веб-интерфейс: `http://localhost:8080`. Compose задаёт пользователя Simple Auth Manager, но фактический пароль генерируется и выводится в логах API Server; смотрите `docker compose logs airflow-api-server`. Проверка состояния: `docker compose ps`; логи: `docker compose logs -f airflow-scheduler`. Остановка без удаления данных: `docker compose down`.

## Airflow и запуск с датой

DAG `bike_demand_pipeline` имеет `schedule=None`, `catchup=False`, одну задачу `PythonOperator`, две повторные попытки с задержкой 5 минут. Scheduler планирует задачи, DAG Processor разбирает файлы DAG, API Server предоставляет интерфейс; LocalExecutor выполняет задачи локально в окружении Airflow.

В UI запустите DAG вручную и передайте JSON-конфигурацию:

```json
{"target_date": "2012-12-01"}
```

Без параметра используется `2012-12-01`. Дата должна существовать вместе с 24 наблюдениями за семь дней до неё; иначе проверки завершатся ошибкой. Для ручного запуска по CLI также можно использовать `docker compose exec airflow-scheduler airflow dags trigger bike_demand_pipeline --conf '{"target_date":"2012-12-01"}'`.

## Alembic

`env.py` читает `DATABASE_URL` из `.env`; команда локально: `poetry run alembic upgrade head`. В репозитории одна начальная миграция, создающая обе таблицы. Compose `airflow-init` запускает миграции metadata Airflow, а не миграции `bike_demand`; для последней используйте Alembic отдельно.

## Проверка результатов

```sql
SELECT prediction_date, prediction_hour, predicted_cnt, model_name, created_at
FROM bike_predictions
WHERE prediction_date = DATE '2012-12-01'
ORDER BY prediction_hour;
```

## Ограничения

- DAG ручной, ежедневного автоматического расписания нет.
- Данные заканчиваются 2012 годом; это не актуальный операционный поток.
- Историческая погода и фактический лаг доступны в backtesting, но не гарантированы при реальном прогнозе будущего.
- Проверка требует ровно 24 строк на целевую дату и на дату-неделю ранее; пропуски не заполняются.
- Локальные учётные данные и секреты в Compose небезопасны для публикации/эксплуатации.
- `src/load_data.py` имеет собственные параметры подключения к `localhost`; они не берутся из Settings.
- Модель, веса и метрики не воспроизводятся автоматически из pipeline.

Учебные заметки: [[docs/obsidian/00 - Главная]].
