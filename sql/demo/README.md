# Демонстрационная PostgreSQL для H1

Проверена на отдельном PostgreSQL **16.2** на Windows. База `yambda_demo` доступна на `127.0.0.1:55432`. На сервере загружены **590 351** реальные строки закреплённого Parquet. Это вся доступная история пользователей из хеш-бакета H1 `SHA256(uid) % 100 = 0`. Полные 47,79 млн событий использованы для EDA на Parquet. [Агрегаты проверки](../../reports/experiments/postgres-demo-h1.json)

## Как устроена база

```mermaid
erDiagram
    LOAD_BATCH ||--o{ EVENT : contains
    LOAD_BATCH ||--o{ RUN_BATCH : selected
    ANALYSIS_RUN ||--o{ RUN_BATCH : includes
    ANALYSIS_RUN ||--o{ FIRST_LISTEN : defines
    ANALYSIS_RUN ||--o{ PAIR_LISTEN_COUNTS : defines
    ANALYSIS_RUN ||--o{ FIRST_LISTEN_DEPTH_BY_LENGTH : defines
```

`core.load_batch` хранит UUID партии, версию, SHA-256, правило отбора и объём. `core.event` хранит исходные поля в типизированном виде с ключом `(batch_id, source_row)`. `source_row` — позиция строки в исходном Parquet с нуля. Дубли и пропуски остаются доступны аналитическим витринам. `analytics.run_batch` связывает версию аналитики с выбранной партией, а `first_listen` и `pair_listen_counts` дают по одной строке на `(analysis_run_id, uid, item_id)`. `first_listen_depth_by_length` содержит агрегаты по окну, длине и источнику. [Схема](001_schema.sql) · [Витрины](../README.md)

## Запуск на Windows

Нужны установленные бинарники PostgreSQL 16 или новее, PowerShell 7, Python и закреплённый Parquet по пути `data/flat/50m/multi_event.parquet`. Запуск создаёт отдельный кластер внутри игнорируемого `data/postgres-demo/` и требует SCRAM-аутентификацию на loopback. Пароль администратора генерируется локально и хранится в зашифрованном DPAPI-файле, доступном тому же пользователю Windows. Укажите свой каталог `bin`.

```powershell
$demoBin = 'C:\Program Files\PostgreSQL\16\bin'
./scripts/start_demo_postgres.ps1 -PostgresBin $demoBin
python -m pip install -r requirements-research.txt

$env:PGHOST = '127.0.0.1'
$env:PGPORT = '55432'
$env:PGUSER = 'yambda_admin'
$demoSecret = Get-Content data/postgres-demo/admin.dpapi | ConvertTo-SecureString
$env:PGPASSWORD = [System.Net.NetworkCredential]::new('', $demoSecret).Password
try {
    python scripts/load_demo_postgres.py --input data/flat/50m/multi_event.parquet `
        --psql (Join-Path $demoBin 'psql.exe') `
        --output reports/experiments/postgres-demo-h1.json
    if ($LASTEXITCODE -ne 0) { throw 'Demo import failed' }
}
finally { Remove-Item Env:PGPASSWORD }
```

Импорт сверяет SHA-256 и объём до загрузки, использует фиксированный `COPY FROM STDIN` и сохраняет строки транзакционно. Повтор с тем же файлом сохраняет идентификаторы партии и исходных строк, обновляет аналитический кэш и повторяет сверку. Открывать отдельную командную базу и выдавать доступы BI следует по [проектным правилам доступа](../../docs/security.md).

## Что показать в SQL

```sql
SELECT source, n_events, n_listen_plus,
       round(100.0 * n_listen_plus / nullif(n_events, 0), 2) AS listen_plus_pct
FROM analytics.listen_plus_by_source
WHERE analysis_run_id = '68fb7cc7-bea4-4dcf-9945-a8551fd6e7f0' AND period_key = 'late'
ORDER BY source;
```

| Источник | Пригодных первых событий | Listen+ | Доля |
|---|---:|---:|---:|
| Рекомендации | 20 160 | 14 976 | 74,29% |
| Самостоятельный выбор | 9 581 | 4 845 | 50,57% |

Импортёр сверяет N, L, охват и парные оценки с Parquet в обоих окнах. Счётчики пары прошли проверку суммы по источникам. Агрегаты глубины используются в [графике по длине](../../presentation/figures/03-h4.png).
