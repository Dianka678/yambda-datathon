# База данных · задание и будущая инструкция

Ответственный: emergreq. Статус: БД не загружена. Стартовый стек: DuckDB + SQL, Python при необходимости. [Источник](https://huggingface.co/datasets/yandex/yambda): flat/50m/multi_event.parquet.

До загрузки записать конкретную ревизию Hugging Face, путь, размер, дату, контрольную сумму/идентификатор файла и фактическую схему. Карточка указывает uid, item_id, timestamp, is_organic, event_type, played_ratio_pct, track_length_seconds. Время имеет точность 5 секунд; проверить единицу и начало отсчёта, не придумывать календарную дату.

## Получение и сборка

Пока не реализовано. D1 должен добавить проверенные команды установки фиксированных зависимостей, загрузки конкретной ревизии и сборки локальной БД в data/. При ограничении среды определить фиксированный набор uid с полной историей и сохранить правило. Исходные данные и БД не коммитить.

## Проектная схема (ещё не реализована)

```mermaid
erDiagram
    USERS ||--o{ RAW_EVENTS : has
    ITEMS ||--o{ RAW_EVENTS : appears_in
    USERS ||--o{ MART_FIRST_LISTENS : has
    ITEMS ||--o{ MART_FIRST_LISTENS : appears_in
    USERS {
        uint32 uid PK
    }
    ITEMS {
        uint32 item_id PK
    }
    RAW_EVENTS {
        uint32 uid FK
        uint32 item_id FK
        uint32 timestamp
        uint8 is_organic
        string event_type
        uint16 played_ratio_pct
        uint32 track_length_seconds
    }
    MART_FIRST_LISTENS {
        uint32 uid FK
        uint32 item_id FK
        uint32 timestamp
        uint8 is_organic
        boolean listen_plus
    }
```

Связи предполагают валидные ключи; строки с проблемами остаются в raw и учитываются отдельно. В raw нет подтверждённого естественного уникального ключа. Mart имеет проектную гранулярность uid–item после согласованного разрешения/исключения ничьих. Таблицы users/items — аналитические справочники; не обещать физические FK без реализации. После D2 заменить схему фактической и описать каждый столбец/слой.

## Пример запроса (для будущей витрины, не запускался)

```sql
SELECT is_organic, count(*) AS n_events,
       sum(CAST(listen_plus AS INTEGER)) AS n_listen_plus,
       avg(CAST(listen_plus AS DOUBLE)) AS share_listen_plus
FROM mart_first_listens
GROUP BY is_organic;
```

Проверка D3: новая БД, полная сборка, counts raw/mart, версии, один пример исключения и сверка запроса с reports/hypothesis.md. Результат и время выполнения записать только после запуска.
