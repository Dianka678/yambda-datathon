# Yambda · Datathon ITAM

Исследование качества музыкальных рекомендаций на Yambda. Второй чекпоинт **4 декабря 2026 года**, внутренняя репетиция **3 декабря**. По презентации открытия сдача **6 декабря в 12:00**, защита **8 декабря**. Слот выступления уточняют организаторы. [Расписание и источники](docs/sources.md)

**Текущий этап.** Готовы аудит и очистка Yambda 50M, исследования на Parquet и SQL-витрины для первых трёх гипотез. Альбомы, исполнители и группы звучания исследованы на отдельной когорте. Для дашборда нужен опубликованный релиз в командной БД. Обучение модели впереди. [Реестр исследований](reports/hypotheses-register.md) · [SQL и проверка](sql/README.md)

## Начать работу

[Скачайте TEAM-AI.md](TEAM-AI.md), загрузите файл в свой ИИ и напишите `Моя роль — ДАННЫЕ`, `Моя роль — ИССЛЕДОВАНИЕ И ML` или `Моя роль — ДАШБОРД И ПРОДУКТ`.

Участники начинают одновременно, читая `flat/50m/multi_event.parquet` напрямую в Python. По умолчанию используем PyArrow. Для локальной разведки можно также использовать Polars или DuckDB поверх Parquet. **PostgreSQL — основная БД** для импорта, проверки гипотезы и витрин. Модель обучаем в Python на версионированном снимке Parquet из PostgreSQL. Для сопоставимости фиксируем одну ревизию, когорту и границу периода. [Команды запуска](docs/start-here.md) · [Архитектура](docs/architecture.md)

| Кто | Что сделать первым | Задача |
|---|---|---|
| `emergreq` | D0 завершён. Передать команде проверенную сводку и перенести согласованные правила в PostgreSQL | [MD для ИИ](roles/d0-parquet-audit.md) · [№5 — пригодность данных](https://github.com/Dianka678/yambda-datathon/issues/5) · [№1 — PostgreSQL](https://github.com/Dianka678/yambda-datathon/issues/1) |
| `pakettu` | На раннем окне сравнить Listen+ по источникам и длине трека. Предложить 2–3 гипотезы с метриками и знаменателями | [MD для ИИ](roles/r0-parquet-hypotheses.md) · [№6 — срезы и гипотезы](https://github.com/Dianka678/yambda-datathon/issues/6) · [№3 — продукт](https://github.com/Dianka678/yambda-datathon/issues/3) |
| `Dianka678` | R1 и R2 на Parquet завершены. Сверить результат после переноса в PostgreSQL, затем вести ML | [№2 — исследование и ML](https://github.com/Dianka678/yambda-datathon/issues/2) |

1. Клонировать `https://github.com/Dianka678/yambda-datathon.git` и начать с актуальной `main`. Для записи в ветки требуется доступ участника.
2. Открыть локальную папку клонированного репозитория в Codex. Прочитать [общие инструкции](AGENTS.md) и [руководство команды](docs/codex-guide.md).
3. Выбрать задание: [инициатор / исследование и ML](roles/01-research-ml.md), [emergreq / данные и БД](roles/02-data-database.md), [pakettu / дашборд и продукт](roles/03-dashboard-product.md). Роли сокомандников предварительные.
4. Создать ветку, например `git switch -c codex/data-load-yambda`, выполнить свой первый этап и открыть PR.

## D0 · качество данных Yambda

В раннем окне `[0, 22 100 000)` по исходным временным бинам проверена хеш-когорта около 1% пользователей. Из **134 001** пары-кандидата исключено **659** (0,49%). Среди **133 342** пригодных первых наблюдаемых прослушиваний **82 905** имеют `played_ratio_pct > 50` (Listen+). Пригодные пары есть у **99** пользователей, из них у **84** представлены оба источника.

| Источник | Пригодные пары | Listen+ | Доля |
|---|---:|---:|---:|
| Рекомендации | 82 242 | 56 069 | 68,18% |
| Organic | 51 100 | 26 836 | 52,52% |

Независимый пересчёт в SQLite и проверка синтетических сценариев дали **2 873 PASS, 0 FAIL**. [Отчёт D0](reports/d0-data-quality.md) · [Манифест](reports/d0/manifest.json) · [Агрегаты](reports/d0/summary.csv) · [Отчёт валидатора](reports/d0/validation/README.md) · [Протокол expected/actual](reports/d0/validation/checks.csv)

Для воспроизведения скачайте [закреплённый Parquet](reports/d0-data-quality.md#воспроизведение) в `data/flat/50m/multi_event.parquet`. Из корня проекта в POSIX-совместимой оболочке выполните:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-d0.txt
python scripts/d0_parquet_audit.py \
  --input data/flat/50m/multi_event.parquet \
  --revision eb2b2586d41846153dfb8d0fd7f63e9509fb5b21 \
  --cutoff 22100000 --cohort 1 --batch-size 65536 --max-rss-mib 1024 \
  --output data/d0-replay-1pct
```

Для повтора выберите другой `--output`, если каталог уже существует. [Команды проверки на синтетике и Parquet](reports/d0/validation/README.md#команды)

## Карта материалов

| Материал | Ссылка |
|---|---|
| Диаграмма Ганта и зависимости | [План](docs/gantt.md), [открываемая HTML-диаграмма](docs/gantt.html) |
| Задания, сроки и передача работы | [План команды](docs/team-plan.md) |
| Идеи из Yandex for Analytics | [Ресерч](research/yandex-for-analytics.md) |
| Источники, ТЗ и статус проверки | [Источники](docs/sources.md) |
| Матрица разделов ТЗ и доказательств | [Чекпоинт](docs/checkpoint.md) |
| Метрики и договорённости о данных | [Метрики](docs/metrics.md), [контракты](docs/contracts.md) |
| БД и получение данных | [БД](docs/database.md), [разбор архива](docs/database-kit-review.md) |
| Дашборд и ML поверх БД | [Архитектура PostgreSQL](docs/architecture.md), [безопасность](docs/security.md) |
| Качество и гипотезы | [Единая сводка](reports/research-summary.md), [реестр гипотез](reports/hypotheses-register.md), [профиль и очистка](reports/dataset-profile.md), [EDA](reports/eda.md), [длина и реакции](reports/length-feedback.md), [альбомы, артисты и звучание](reports/catalog-analysis.md), [диагностика дизлайков](reports/dislike-diagnostics.md), [недельная динамика](reports/weekly-adaptation.md), [эксперимент одного слота](reports/artist-slot.md), [продолжение по артисту и альбому](reports/album-signal.md), [задержка и смена звучания](reports/context-timing.md), [угасание интереса к звучанию](reports/temporary-taste.md), [SQL-витрины](sql/README.md) |
| ML | [Постановка](docs/ml.md), [каталог реализации](ml/README.md) |
| Дашборд | [Задание и будущий запуск](dashboard/README.md) |
| Презентация | [Сценарий](presentation/README.md) |

## PostgreSQL, дашборд и ML

[Демонстрационная PostgreSQL с реальными данными H1](sql/demo/README.md) · [Графики и сценарий чекпоинта](presentation/checkpoint-story.md)

Правила выбора событий и основные агрегаты перенесены в исполняемые SQL-витрины. При публикации отчёт и дашборд используют агрегаты одной версии `analysis_run_id`. Модель получает отдельный снимок, где признаки рассчитаны по данным, доступным на момент прогноза. Для автономной демонстрации предусмотрен CSV с агрегатами той же версии. [Архитектура](docs/architecture.md) · [Контракты](docs/contracts.md)

Все значения в SQL передаются связанными параметрами. Дашборд и ML используют отдельные роли только для чтения. Пароли, сырые данные, базы и модели хранятся вне Git. Проверки выполнения запросов и прав доступа проводятся после реализации. [Правила безопасности](docs/security.md)
