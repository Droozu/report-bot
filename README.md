# Report Platform (Red Database / Firebird 3+)

## Features

- Declarative report folders: `report.yaml`, `query.sql`, optional `render.py`
- Read-only SQL guard (`SELECT` / `WITH`)
- Operator-friendly CLI
- CSV and XLSX outputs
- Matrix or Telegram Bot API delivery with retry
- Strict validation using Pydantic v2
- Extensible service / infra split

## Quick start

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

## Configuration model

- `config/app.yaml` — app-level configuration
- `.env` — secrets and environment-specific values
- `reports/<report_id>/report.yaml` — report definition
- `reports/<report_id>/query.sql` — SQL text
- `reports/<report_id>/render.py` — optional local DataFrame transformer

## CLI

```bash
report_platform --help
report_platform validate
report_platform get-reports-list
report_platform update-reports-list
report_platform delete-report-from-list sales_daily
report_platform run sales_daily --param start_date=2026-03-01 --param end_date=2026-03-15


## Project goals

Automate Routine Tasks: Eliminate the need for manual database querying, data processing, and file distribution, saving significant time and reducing human error.
Ensure Data Consistency: Generate standardized, reliable data extracts by applying consistent processing and transformation rules to every query result.
Streamline Reporting: Create a reliable pipeline for generating and delivering regular reports (daily, weekly, etc.) to stakeholders via a convenient communication channel (Matrix or Telegram).
Improve Accessibility: Make critical data easily accessible to team members directly in a familiar messaging app (Matrix or Telegram), eliminating the need to access database interfaces or shared folders.
Build a Modular Foundation: Develop a well-structured, maintainable codebase that allows for easy future modifications, such as adding new data sources, output formats, or notification channels.
Ensure Reliability & Error Handling: Implement robust logging, exception handling, and notification mechanisms to ensure the process runs smoothly and alerts administrators of any failures.
Simplify User Interaction: Provide a clear and simple interface for triggering the process (e.g., via a Matrix or Telegram bot command, scheduled task, or one-click script), requiring minimal technical knowledge from the end-user.

- Build a stable reporting pipeline: Red DB / Firebird -> artifact (`xlsx`/`csv`) -> Matrix or Telegram.
- Keep report definitions declarative: per-report folder with `report.yaml` and `query.sql` and `render.py` .
- Enforce safety: only read-only SQL for report execution (`SELECT`/`WITH` when guards enabled).
- Keep extension points simple: local report renderer
- Preserve operator ergonomics via CLI commands (`get_reports_list`, `update_reports_list`, `delete_report_from_list`,`validate`, `run`).


## Architectural decisions

1. Filesystem is the source of truth for report definitions.
Each report lives in its own folder:
report.yaml — declarative metadata
query.sql — SQL only
render.py — optional local renderer
That keeps reports portable, reviewable, and easy to add without touching core code.

2. Use a layered package, not a flat script bundle.
Split into:
models — Pydantic schemas
services — orchestration logic
infra — Firebird, Matrix or Telegram, file writers, filesystem access
cli — Typer commands
This keeps the pipeline stable as the project grows.
3. Make report execution deterministic.
Execution flow should always be:
load config -> load report -> validate -> enforce SQL guard -> execute query -> dataframe -> render -> artifact -> deliver -> log
That directly supports consistency and reliability.
4. Keep extension points intentionally narrow.
Only two main plugin points:
report-local render.py
package fallback renderer

5. Support positional SQL binding explicitly.
Because Firebird uses ?, the YAML must define placeholders_order.
That avoids ambiguity and makes validation possible before runtime.

6. Separate global config from per-report config.
Global app config handles infrastructure.
Per-report YAML handles business/report behavior.

7. Keep operator commands simple and stable.
Your required commands are good. I would preserve them exactly.

## Repository structure tree

report_platform/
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
│       │   ├── telegram.py
│       │   └── matrix.py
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
│       │   ├── matrix_delivery.py
│       │   ├── Telegram_delivery.py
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
│       │   ├── matrix/
│       │   │   ├── __init__.py
│       │   │   └── matrix.py
│       │   │
│       │   ├── telegram/
│       │   │   ├── __init__.py
│       │   │   └── telegram.py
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
    │   └── test_Matrix_delivery.py
    │
    └── integration/
        ├── test_validate_command.py
        ├── test_run_command.py
        └── test_report_loading.py


## Structure informtion

reports/

This is the business-facing layer.
Analysts or developers can add a report without editing core infrastructure.

models/

All validated contracts live here.
That prevents “dict soup” and makes CLI, config, report loading, execution, and delivery consistent.

services/

This is the orchestration layer.
It should contain business workflow, not network or file I/O details.

infra/

All side effects live here:
DB access
filesystem
xlsx/csv writing
Matrix HTTP
Telegram HTTP

This makes testing much easier.

state/reports_list.yaml

This is useful for your operator CLI commands.
I would use it as a registry of reports that are currently exposed to operators or bot menus.


## Require  non-negotiables:

src/ layout
strict Pydantic models everywhere
filesystem-based report definitions
explicit placeholder ordering
local renderer only for dataframe transformation
artifact generation centralized in core code
Matrix delivery centralized in core code
Telegram delivery centralized in core code
registry file separate from report definitions
validate-before-run workflow
read-only SQL guard enabled by default
That gives you a stable foundation for:
new data sources
new artifact formats
new delivery channels
scheduler integration later
Matrix bot interaction later
Telegram bot interaction later
without rewriting the whole system.


## app.example.yaml example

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
  default_source: "DEFAULT_DB"
  sources:
`    DEFAULT_DB:
      host: "${DEFAULT_DBDB_HOST}"
      port: 3050
      database: "${DEFAULT_DB_DATABASE}"
      user: "${DEFAULT_DB_USER}"
      password: "${DEFAULT_DB_PASSWORD}"`
      charset: "UTF8"
      role: null
      read_only: true
      connect_timeout_seconds: 15
      statement_timeout_seconds: 300

delivery:
telegram:
  bot_token: "${TELEGRAM_BOT_TOKEN}"
  api_base_url: "https://api.telegram.org"
  default_chat_ids: []
  admin_chat_ids: []
  parse_mode: "HTML"
  disable_notification: false
  connect_timeout_seconds: 10
  read_timeout_seconds: 120
  retry:
    attempts: 4
    wait_seconds: 2
    max_wait_seconds: 20

  Matrix:
    HOMESERVER:"https://matrix.example.ru"
    MXID: "@bot:matrix.example.ru"
    PASSWORD: os.environ.get("MATRIX_BOT_PASSWORD")
    TOKEN: os.environ.get("MATRIX_ACCESS_TOKEN")  # ...или access token
    DEFAULT_ROOM_ID: "!name:matrix.example.ru"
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

  report.yaml example

  ```yaml
  api_version: 1

id: "sales_daily"
name: "Daily Sales Report"
enabled: true

description: >
  Extracts daily sales from Red DB, applies local rendering,
  generates an XLSX artifact, and sends it to Telegram or Matrix.

tags:
  - "sales"
  - "daily"
  - "finance"

source: "DEFAULT_DB"

parameters:
  - name: "start_date"
    type: "date"
    required: true
    description: "Inclusive period start"

  - name: "end_date"
    type: "date"
    required: true
    description: "Inclusive period end"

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
  package_fallback: "infra.renderers.table_renderer:render_dataframe"
  options:
    sort_by:
      - "sale_date"
      - "customer_name"
    rename_columns:
      sale_date: "Sale date"
      customer_name: "Customer"
      amount: "Amount"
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
    sheet_name: "Sales"
    freeze_panes: "A2"
    auto_filter: true
    auto_width: true

delivery:
  Matrix:
    enabled: true
    chat_ids:
      - "!AbWpgAqsndiYcqUrFM:messenger.red-soft.ru"
      - "!kpfoWWmRANpYZxUCoa:messenger.red-soft.ru"
    caption_template: |
      <b>Daily Sales Report</b>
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

Minimal valid report example
report.yaml

  ```yaml
api_version: 1
id: "stock_snapshot"
name: "Stock Snapshot"
enabled: true
source: "DEFAULT_DB"

parameters: []

query:
  file: "query.sql"
  placeholders_order: []
  guard:
    enabled: true
    allow_with: true

render:
  package_fallback: "infra.renderers.dataframe_passthrough:render"

output:
  format: "csv"
  filename_template: "stock_snapshot.csv"

delivery:
  Matrix:
    enabled: false
```
