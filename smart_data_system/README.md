# Smart Data Processing & Validation Dashboard

A full-stack Python web application built with Flask that validates user input, processes datasets, and visualises results — showcasing advanced Python concepts.

---

## Quick Start

```bash
# 1. Create & activate virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python app.py

# 4. Open in browser
http://127.0.0.1:5000
```

---

## Project Structure

```
smart_data_system/
├── app.py                        # Flask entry point
├── requirements.txt
├── templates/
│   └── index.html                # Single-page UI
├── static/
│   ├── style.css
│   └── script.js
├── data/
│   └── datasets.json             # Serialised results
├── modules/
│   ├── validation.py             # Regex validators + abstract base class
│   ├── processing.py             # DataProcessor (multiple inheritance)
│   ├── serialization.py          # JSON save/load
│   ├── threading_tasks.py        # Multithreading
│   └── multiprocessing_tasks.py  # Multiprocessing
└── utils/
    ├── decorators.py             # log_decorator, timer_decorator
    ├── iterators.py              # DatasetIterator (custom iterator)
    ├── generators.py             # chunk_generator, stats_generator
    └── mixins.py                 # TimestampMixin, RepresentationMixin
```

---

## Concepts Implemented

| Requirement | Where |
|---|---|
| Custom Iterator | `utils/iterators.py` — `DatasetIterator` |
| Generator | `utils/generators.py` — `chunk_generator`, `stats_generator` |
| Decorators | `utils/decorators.py` — `log_decorator`, `timer_decorator`, `validate_input` |
| Abstract Class | `modules/validation.py` — `BaseValidator`; `modules/processing.py` — `BaseProcessor` |
| Multiple Inheritance | `DataProcessor(BaseProcessor, TimestampMixin, RepresentationMixin)` |
| Operator Overloading | `DataProcessor.__add__`, `__len__` |
| Mixin Classes | `TimestampMixin`, `RepresentationMixin` |
| Regex Validation | `modules/validation.py` — name, email, phone, password patterns |
| Multithreading | `modules/threading_tasks.py` |
| Multiprocessing | `modules/multiprocessing_tasks.py` |
| JSON Serialisation | `modules/serialization.py` |
| NumPy / Pandas | `modules/processing.py` — statistics computation |
| Matplotlib | Backend-ready (chart data served to Chart.js frontend) |

---

## Usage

1. Fill in name, email, phone, password (all validated with regex).
2. Optionally upload a `.csv` or `.json` dataset.  
   If no file is uploaded, a built-in sample dataset is used.
3. Click **Process & Analyse** to see:
   - Column statistics (mean, median, std, min, max)
   - Bar chart and line trend chart
   - Results from threaded and multiprocess analysis
4. Results are saved to `data/datasets.json`.

---

## Validation Rules

| Field | Rule |
|---|---|
| Name | 2–50 alphabetic characters |
| Email | Standard email format |
| Phone | 10-digit Indian mobile (6–9 prefix, optional +91) |
| Password | 8+ chars, 1 uppercase, 1 digit, 1 special character |
