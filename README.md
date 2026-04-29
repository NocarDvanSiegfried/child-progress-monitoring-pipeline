# child-progress-monitoring-pipeline

Python pipeline for detecting stagnation in child development sessions (RAS/OVZ case).

## Stack

- Python 3.11+
- pandas, numpy
- pytest
- matplotlib

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run pipeline

```bash
python -m src.interfaces.cli --input "data/children_sessions (Data Scientist).xlsx" --out reports --min-days 28
```

Optional filter for one child:

```bash
python -m src.interfaces.cli --input "data/children_sessions (Data Scientist).xlsx" --out reports --min-days 28 --case СП01
```

Function-level usage:

```python
import pandas as pd
from src.application.detect_stagnation import detect_stagnation
from src.infrastructure.io_excel import load_sessions_excel

sessions_df = load_sessions_excel("data/children_sessions (Data Scientist).xlsx", allow_future_dates=True, allow_duplicates=True)
report_df = detect_stagnation(sessions_df, min_days=28, allow_future_dates=True, allow_duplicates=True)
print(report_df.head())
```

## Outputs

- `reports/stagnation_report.csv`
- `reports/stagnation_report.xlsx`
- `reports/plots/*.png`
- `reports/summary.md`

## Tests

```bash
pytest -q
```

## Docker Run

Build image:

```bash
docker build -t child-progress-pipeline .
```

Run container:

```bash
docker run --rm child-progress-pipeline
```

Run with mounted local reports directory:

```bash
docker run --rm -v ${PWD}/reports:/app/reports child-progress-pipeline
```

PowerShell variant:

```powershell
docker run --rm -v "${PWD}\reports:/app/reports" child-progress-pipeline
```

## How to verify service

- Run `pytest -q` and ensure all tests pass
- Run CLI command and check that all output artifacts are generated
- Validate that `summary.md` has risk distribution and top cases
- Open plots in `reports/plots` and confirm trend line + stagnation window marker
- Add plot screenshots to repository from generated files in `reports/plots` (for assignment submission requirement)

## Technology choices and why

- `pandas`: tabular processing, grouping, time-based analysis
- `pytest`: deterministic fast unit tests
- `matplotlib`: lightweight static chart generation for report exports
- `argparse`: zero-dependency CLI interface

## Compromises and assumptions

- Stagnation rule is intentionally simple: no positive score delta over `min_days`
- `score` missing values are dropped, not imputed
- CLI mode is tolerant to future dates/duplicates in source file (normalizes them)
- Risk model is heuristic (`high/medium/low`) and explainable, not clinically validated
- Column mapping currently supports `child_id -> child_code` and `assessment_score -> score`

## Architecture

- `src/infrastructure/io_excel.py`: Excel loading
- `src/infrastructure/validators.py`: schema and data-quality validation
- `src/application/detect_stagnation.py`: stagnation detection logic
- `src/infrastructure/reporters.py`: exports and chart generation
- `src/application/summarize.py`: supervisor markdown summary
- `src/interfaces/cli.py`: command-line interface

# Мотивационное письмо

Мне интересен этот проект, потому что он решает реальную проблему. Здесь данные помогают педагогам быстрее понимать, есть ли у ребёнка прогресс, где начался застой и когда нужно пересмотреть программу. Мне нравится, что результат работы полезен для специалистов, которые с ними работают.

Моя роль в команде

Вижу себя человеком, который может взять на себя работу с данными и пайплайном: загрузка таблиц, проверка качества данных, расчёт прогресса, поиск случаев застоя, отчёты и графики. Также мне интересно разбираться в логике продукта.

Сколько времени готов уделять

Готов уделять проекту около 40 часов в неделю в течение ближайших 3-6 месяцев. На этапе активной разработки могу при необходимости выделять больше времени.