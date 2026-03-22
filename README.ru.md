# Платформа отчётов (Red Database / Firebird 3+)

## Функциональность

- Декларативные папки отчётов: `report.yaml`, `query.sql`, опциональный `render.py`
- Защита SQL на чтение (`SELECT` / `WITH`)
- Удобный для операторов CLI
- Выходные форматы CSV и XLSX
- Доставка через mautrix API с повторными попытками
- Строгая валидация с использованием Pydantic v2
- Расширяемая архитектура с разделением служб и инфраструктуры

## Быстрый старт

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
pip install -e ".[dev]"
cp .env.example .env
cp config/app.example.yaml config/app.yaml
report_platform validate
report_platform get-reports-list
report_platform run sales_daily --param start_date=2026-03-01 --param end_date=2026-03-15
```

## Модель конфигурации

- `config/app.yaml` — конфигурация уровня приложения
- `.env` — секреты и переменные окружения
- `reports/<report_id>/report.yaml` — определение отчёта
- `reports/<report_id>/query.sql` — текст SQL
- `reports/<report_id>/render.py` — опциональный локальный трансформер DataFrame

## CLI

```bash
report_platform --help
report_platform validate
report_platform get-reports-list
report_platform update-reports-list
report_platform delete-report-from-list sales_daily
report_platform run sales_daily --param start_date=2026-03-01 --param end_date=2026-03-15
```

## Цели проекта

**Автоматизация рутинных задач:** исключить необходимость ручного запроса к базе данных, обработки данных и распределения файлов, экономя значительное время и снижая вероятность ошибок.

**Обеспечение согласованности данных:** создавать стандартизированные, надёжные выборки данных путём применения единообразных правил обработки и трансформации к каждому результату запроса.

**Оптимизация отчётности:** создать надёжный конвейер для генерации и доставки регулярных отчётов (ежедневно, еженедельно и т.д.) заинтересованным лицам через удобный канал связи (Telegram).

**Повышение доступности:** сделать критически важные данные легко доступными членам команды непосредственно в привычном мессенджере (Telegram), избегая необходимости доступа к интерфейсам баз данных или общим папкам.

**Создание модульной основы:** разработать хорошо структурированную, поддерживаемую кодовую базу, которая позволяет легко вносить изменения в будущем, такие как добавление новых источников данных, форматов выходных данных или каналов уведомлений.

**Обеспечение надёжности и обработки ошибок:** внедрить надёжное логирование, обработку исключений и механизмы уведомлений для обеспечения бесперебойной работы процесса и оповещения администраторов о любых сбоях.

**Упрощение взаимодействия пользователей:** предоставить чёткий и простой интерфейс для запуска процесса (например, через команду бота Telegram, запланированную задачу или скрипт в один клик), требующий минимальных технических знаний от конечного пользователя.

**Краткая версия целей:**

- Построить стабильный конвейер отчётов: Red DB / Firebird → артефакт (`xlsx`/`csv`) → Telegram.
- Сохранять определения отчётов декларативными: папка на отчёт с `report.yaml`, `query.sql` и `render.py`.
- Обеспечивать безопасность: только SQL на чтение для выполнения отчётов (`SELECT`/`WITH` при включённых защитах).
- Поддерживать простые точки расширения: локальный рендеринг отчётов.
- Сохранять удобство использования операторами через команды CLI (`get_reports_list`, `update_reports_list`, `delete_report_from_list`, `validate`, `run`).

## Архитектурные решения

**1. Файловая система — источник истины для определений отчётов.**

Каждый отчёт находится в своей папке:
- `report.yaml` — декларативные метаданные
- `query.sql` — только SQL
- `render.py` — опциональный локальный рендеринг

Это делает отчёты портативными, легко проверяемыми и простыми в добавлении без необходимости трогать основной код.

**2. Использовать многоуровневый пакет, а не плоский набор скриптов.**

Разделение на:
- `models` — схемы Pydantic
- `services` — логика оркестрации
- `infra` — Firebird, Telegram, писатели файлов, доступ к файловой системе
- `cli` — команды Typer

Это поддерживает стабильность конвейера по мере роста проекта.

**3. Сделать выполнение отчётов детерминированным.**

Поток выполнения всегда должен быть:
`load config` → `load report` → `validate` → `enforce SQL guard` → `execute query` → `dataframe` → `render` → `artifact` → `deliver` → `log`

Это напрямую поддерживает консистентность и надёжность.

**4. Сохранять точки расширения намеренно узкими.**

Только две основные точки подключения:
- `report-local render.py`
- `package fallback renderer`

**5. Явно поддерживать позиционное связывание SQL.**

Поскольку Firebird использует `?`, YAML должен определять `placeholders_order`.
Это избегает неоднозначности и делает валидацию возможной перед выполнением.

**6. Разделировать глобальную конфигурацию и конфигурацию по отчётам.**

Глобальная конфигурация приложения обрабатывает инфраструктуру.
YAML каждого отчёта обрабатывает бизнес-логику и поведение отчёта.

**7. Поддерживать команды операторов простыми и стабильными.**

Требуемые команды хороши. Рекомендуется сохранить их в точности.

## Дерево структуры репозитория

```
report_platform-v2/
├── pyproject.toml
├── README.md
├── .env.example
├── .gitignore
├── ruff.toml
├── mypy.ini
├── pytest.ini
│
├── config/
│   ├── app.example.yaml
│   └── logging.example.yaml
│
├── reports/
│   ├── summery_report/
│   │   ├── report.yaml
│   │   ├── query.sql
│   │   ├── render.py
│   │   ├── data_model_list.py
│   │   ├── template.xlsx
│   │   └── tests/
│   │       └── test_render.py
│   │
│   ├── TCCFDALIC/
│   │   ├── report.yaml
│   │   ├── query.sql
│   │   ├── render.py
│   │   ├── template.xlsx
│   │   └── tests/
│   │       └── test_render.py
│   │
│   └── epgu_gadn_monitoring/
│       ├── report.yaml
│       ├── query.sql
│       └── render.py
│
├── state/
│   └── reports_list.yaml
│
├── logs/
│   └── .gitkeep
│
├── runtime/
│   ├── artifacts/
│   └── tmp/
│
├── src/
│   └── report_platform/
│       ├── __init__.py
│       ├── __main__.py
│       │
│       ├── cli/
│       │   ├── __init__.py
│       │   ├── app.py
│       │   ├── commands/
│       │   │   ├── get_reports_list.py
│       │   │   ├── update_reports_list.py
│       │   │   ├── delete_report_from_list.py
│       │   │   ├── validate.py
│       │   │   └── run.py
│       │   └── printers.py
│       │
│       ├── config/
│       │   ├── __init__.py
│       │   ├── settings.py
│       │   ├── loader.py
│       │   └── logging.py
│       │
│       ├── models/
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── enums.py
│       │   ├── settings.py
│       │   ├── report.py
│       │   ├── registry.py
│       │   ├── execution.py
│       │   ├── artifact.py
│       │   └── telegram.py
│       │
│       ├── services/
│       │   ├── __init__.py
│       │   ├── report_catalog.py
│       │   ├── report_registry.py
│       │   ├── report_validator.py
│       │   ├── sql_guard.py
│       │   ├── query_executor.py
│       │   ├── renderer_resolver.py
│       │   ├── artifact_builder.py
│       │   ├── telegram_delivery.py
│       │   └── report_runner.py
│       │
│       ├── infra/
│       │   ├── __init__.py
│       │   ├── db/
│       │   │   ├── __init__.py
│       │   │   └── firebird_client.py
│       │   │
│       │   ├── artifacts/
│       │   │   ├── __init__.py
│       │   │   ├── csv_writer.py
│       │   │   └── xlsx_writer.py
│       │   │
│       │   ├── telegram/
│       │   │   ├── __init__.py
│       │   │   └── bot_client.py
│       │   │
│       │   ├── reports/
│       │   │   ├── __init__.py
│       │   │   ├── file_loader.py
│       │   │   └── local_renderer_loader.py
│       │   │
│       │   └── renderers/
│       │       ├── __init__.py
│       │       ├── dataframe_passthrough.py
│       │       ├── table_renderer.py
│       │       └── summary_renderer.py
│       │
│       ├── utils/
│       │   ├── __init__.py
│       │   ├── dates.py
│       │   ├── files.py
│       │   ├── get_worked_timer.py
│       │   ├── import_strings.py
│       │   ├── load_data_from_json.py
│       │   ├── load_module_from_path.py
│       │   └── placeholders.py
│       │
│       └── exceptions/
│           ├── __init__.py
│           ├── base.py
│           ├── config.py
│           ├── validation.py
│           ├── sql.py
│           ├── delivery.py
│           └── execution.py
│
└── tests/
    ├── conftest.py
    ├── unit/
    │   ├── test_report_models.py
    │   ├── test_sql_guard.py
    │   ├── test_renderer_resolver.py
    │   ├── test_csv_writer.py
    │   ├── test_xlsx_writer.py
    │   └── test_telegram_delivery.py
    │
    └── integration/
        ├── test_validate_command.py
        ├── test_run_command.py
        └── test_report_loading.py
```

## Информация о структуре

### `reports/`

Это уровень, ориентированный на бизнес.
Аналитики или разработчики могут добавить отчёт без редактирования основной инфраструктуры.

### `models/`

Здесь живут все проверенные контракты.
Это предотвращает "супы из словарей" и обеспечивает консистентность CLI, конфигурации, загрузки отчётов, выполнения и доставки.

### `services/`

Это уровень оркестрации.
Должен содержать бизнес-логику рабочего процесса, но не детали сетевого или файлового ввода-вывода.

### `infra/`

Здесь живут все побочные эффекты:
- Доступ к БД
- Файловая система
- Запись XLSX/CSV
- HTTP для Telegram

Это значительно облегчает тестирование.

### `state/reports_list.yaml`

Это полезно для команд CLI вашего оператора.
Рекомендуется использовать это как реестр отчётов, которые в настоящее время открыты операторам или меню бота.

## Обязательные требования (non-negotiables):

- Структура `src/`
- Строгие модели Pydantic везде
- Определения отчётов на основе файловой системы
- Явный порядок заполнителей
- Локальный рендеринг только для трансформации DataFrame
- Создание артефактов централизовано в основном коде
- Доставка Telegram централизована в основном коде
- Файл реестра отдельно от определений отчётов
- Рабочий процесс "validate-before-run"
- Защита SQL на чтение включена по умолчанию

Это даёт вам стабильную основу для:
- новых источников данных
- новых форматов выходных данных
- новых каналов доставки
- интеграции планировщика позже
- взаимодействия с ботом Telegram позже

без переписывания всей системы.

## Пример app.example.yaml

```yaml
app:
  name: "report_platform"
  env: "prod"
  timezone: "Europe/Tallinn"
  debug: false

paths:
  reports_dir: "./reports"
  state_dir: "./state"
  runtime_dir: "./runtime"
  artifacts_dir: "./runtime/artifacts"
  temp_dir: "./runtime/tmp"
  logs_dir: "./logs"
  reports_list_file: "./state/reports_list.yaml"

database:
  default_source: "red_db"
  sources:
    red_db:
      host: "${RED_DB_HOST}"
      port: 3050
      database: "${RED_DB_DATABASE}"
      user: "${RED_DB_USER}"
      password: "${RED_DB_PASSWORD}"
      charset: "UTF8"
      role: null
      read_only: true
      connect_timeout_seconds: 15
      statement_timeout_seconds: 300

telegram:
  bot_token: "${TELEGRAM_BOT_TOKEN}"
  api_base_url: "https://api.telegram.org"
  default_chat_ids:
    - -1001234567890
  admin_chat_ids:
    - -1001111111111
  parse_mode: "HTML"
  disable_notification: false
  connect_timeout_seconds: 10
  read_timeout_seconds: 120
  retry:
    attempts: 4
    wait_seconds: 2
    max_wait_seconds: 20

sql_guard:
  enabled: true
  allow_with: true
  deny_keywords:
    - "insert"
    - "update"
    - "delete"
    - "merge"
    - "alter"
    - "drop"
    - "truncate"
    - "execute"
    - "create"
    - "grant"
    - "revoke"

execution:
  default_output_format: "xlsx"
  default_fail_on_empty: false
  cleanup_temp_files: true
  max_dataframe_rows: 1000000

logging:
  level: "INFO"
  json: false
  file_enabled: true
  file_path: "./logs/app.log"
  rich_tracebacks: true

reports_registry:
  auto_discover_from_reports_dir: true
  keep_disabled_reports: true
```

## Пример report.yaml

```yaml
api_version: 1

id: "sales_daily"
name: "Ежедневный отчёт по продажам"
enabled: true

description: >
  Извлекает ежедневные продажи из Red DB, применяет локальный рендеринг,
  генерирует артефакт XLSX и отправляет его в Telegram.

tags:
  - "sales"
  - "daily"
  - "finance"

source: "red_db"

parameters:
  - name: "start_date"
    type: "date"
    required: true
    description: "Начало периода (включительно)"

  - name: "end_date"
    type: "date"
    required: true
    description: "Конец периода (включительно)"

  - name: "region"
    type: "choice"
    required: false
    default: "all"
    choices:
      - "all"
      - "north"
      - "south"
      - "east"
      - "west"

  - name: "min_amount"
    type: "float"
    required: false
    default: 0

query:
  file: "query.sql"
  placeholders_order:
    - "start_date"
    - "end_date"
    - "region"
    - "min_amount"
  fetch_size: 10000
  timeout_seconds: 300
  guard:
    enabled: true
    allow_with: true
    deny_keywords:
      - "insert"
      - "update"
      - "delete"
      - "merge"
      - "alter"
      - "drop"
      - "truncate"
      - "execute"
      - "create"
      - "grant"
      - "revoke"

render:
  local_file: "render.py"
  callable: "render"
  package_fallback: "report_platform.infra.renderers.table_renderer:render_dataframe"
  options:
    sort_by:
      - "sale_date"
      - "customer_name"
    rename_columns:
      sale_date: "Дата продажи"
      customer_name: "Клиент"
      amount: "Сумма"
    date_format: "%Y-%m-%d"
    decimal_places: 2

output:
  format: "xlsx"
  filename_template: "sales_daily_{start_date}_{end_date}.xlsx"

  csv:
    delimiter: ";"
    encoding: "utf-8-sig"
    include_index: false

  xlsx:
    sheet_name: "Продажи"
    freeze_panes: "A2"
    auto_filter: true
    auto_width: true

delivery:
  telegram:
    enabled: true
    chat_ids:
      - -1001234567890
      - -1009876543210
    caption_template: |
      <b>Ежедневный отчёт по продажам</b>
      Период: {start_date} - {end_date}
      Строк: {row_count}
    send_as_document: true
    disable_notification: false

notifications:
  notify_admin_on_failure: true
  notify_admin_on_success: false

schedule:
  cron: "0 7 * * 1-5"
  timezone: "Europe/Tallinn"

runtime:
  fail_on_empty: false
  cleanup_local_artifact: false
  max_rows: 200000
```

## Минимальный достаточный пример report.yaml

```yaml
api_version: 1
id: "stock_snapshot"
name: "Снимок складских запасов"
enabled: true
source: "red_db"

parameters: []

query:
  file: "query.sql"
  placeholders_order: []
  guard:
    enabled: true
    allow_with: true

render:
  package_fallback: "report_platform.infra.renderers.dataframe_passthrough:render"

output:
  format: "csv"
  filename_template: "stock_snapshot.csv"

delivery:
  telegram:
    enabled: false
```
