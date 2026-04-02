# 🔥 Smart Data Processing & Validation Dashboard

> A full-stack Python web application that takes raw CSV/JSON datasets and turns them into interactive dashboards with real-time statistics, dynamic charts, multi-threading, multiprocessing, and PDF reporting — all wrapped in a sleek dark-themed UI.

---

## 📌 What This Project Actually Does

You upload a file. The app validates your identity using regex, processes the dataset using pandas + numpy, cleans it, generates 6 types of charts, computes detailed column statistics, stores session data in JSON, and lets you download a full PDF report.

It's not just a "show me some graphs" app. Every single feature ties directly to a Python concept — intentionally.

---

## 🗂️ Project Structure

```
smart_data_system/
│
├── app.py                        ← Flask app, all API routes
├── requirements.txt              ← All dependencies
├── README.md                     ← You're reading this
│
├── templates/
│   ├── index.html                ← Upload + validation page
│   └── dashboard.html            ← Analytics dashboard
│
├── static/
│   ├── css/style.css             ← Dark/light theme, glassmorphism
│   ├── js/script.js              ← Client-side validation, API calls
│   ├── logo.jpg                  ← Project logo
│   └── bg.jpg                    ← Background image
│
├── modules/
│   ├── processing.py             ← Core data processing (pandas, numpy)
│   ├── validation.py             ← Regex-based input validation
│   ├── visualization.py          ← Matplotlib chart generation
│   ├── comparison.py             ← Dataset comparison logic
│   ├── report_generator.py       ← PDF generation (reportlab)
│   ├── threading_tasks.py        ← Multi-threaded stats + cleaning
│   ├── multiprocessing_tasks.py  ← Parallel chart generation
│   └── serialization.py          ← JSON session storage
│
├── utils/
│   ├── decorators.py             ← 6 custom decorators
│   ├── iterators.py              ← 5 custom iterator classes
│   ├── generators.py             ← 4 generator functions
│   └── mixins.py                 ← Mixin classes + abstract base
│
└── data/
    ├── datasets.json             ← Session storage file
    └── uploads/                  ← Uploaded dataset files
```

---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.8 or above
- pip
- A terminal (PowerShell on Windows)

### Step 1 — Clone / Navigate to project folder

```powershell
cd smart_data_system
```

### Step 2 — Create & activate virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

> If you get an execution policy error, run:
> `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

### Step 3 — Install dependencies

```powershell
pip install -r requirements.txt
```

Or manually:

```powershell
pip install flask numpy pandas matplotlib openpyxl reportlab flask-cors
```

### Step 4 — Run the application

```powershell
python app.py
```

### Step 5 — Open in browser

```
http://127.0.0.1:5000
```

---

## 🧪 Sample Dataset (for quick testing)

Create a file called `sample.csv` and paste this:

```csv
name,age,salary,department,score
Alice,28,55000,Engineering,88
Bob,34,72000,Marketing,76
Carol,25,48000,Design,91
David,41,89000,Engineering,82
Eve,30,63000,Marketing,79
Frank,27,51000,Design,95
Grace,35,77000,Engineering,87
Henry,29,58000,Marketing,73
Iris,32,69000,Design,89
Jack,38,85000,Engineering,84
```

---

## 🐍 Python Concepts Implemented

This is the part that actually matters for the assignment. Every concept is real, not faked.

---

### 1. Iterators & Generators — `utils/iterators.py` + `utils/generators.py`

**Custom Iterators (5 classes):**

| Class | What it does |
|---|---|
| `DatasetIterator` | Iterates rows with `peek()`, `skip()`, `reset()`, and progress tracking |
| `FilteredIterator` | Filters rows based on a callable condition |
| `CSVFileIterator` | Streams CSV line-by-line without loading the whole file |
| `ColumnIterator` | Yields one column at a time from the DataFrame |
| `BatchIterator` | Splits data into chunks — used by multiprocessing |

All implement `__iter__` and `__next__` manually. `DatasetIterator` also implements `__len__` and `__bool__`.

**Generator Functions (4):**

```python
chunk_generator(df, size)       # yields DataFrames in chunks
csv_row_generator(filepath)     # lazy reads CSV rows
missing_value_generator(df)     # yields only rows with nulls
numeric_column_generator(df)    # yields numeric columns one by one
```

Generators are used inside `DataProcessor.clean_data()` to handle missing values without loading everything into memory.

---

### 2. Decorators & Closures — `utils/decorators.py`

Six decorators, all written from scratch using `functools.wraps`:

| Decorator | Type | What it does |
|---|---|---|
| `@log_decorator` | Basic | Logs every function call with timestamp |
| `@timer_decorator` | Basic | Measures and logs execution time |
| `@validate_input` | Basic | Checks that args are not None/empty |
| `@error_handler` | Basic | Wraps function in try/except, returns error dict |
| `@rate_limiter` | Closure | Limits how often a function can be called (uses closure state) |
| `@cache_result` | Closure | Caches return values by arguments (manual memoization) |

`rate_limiter` and `cache_result` are true closures — they maintain state via the enclosing scope, not class variables.

Every module function in `modules/` is stacked with `@log_decorator @timer_decorator @error_handler`.

---

### 3. Advanced OOP — `utils/mixins.py`

**Four Mixin Classes:**

```python
class LogMixin          # timestamped logging with severity levels
class SerializeMixin    # save/load any object as JSON
class StatsMixin        # manual mean, median, std, IQR, outlier detection
class ValidationMixin   # regex patterns for email/phone/password/file
```

**Abstract Base Class:**

```python
from abc import ABC, abstractmethod

class BaseProcessor(ABC, LogMixin, SerializeMixin, StatsMixin, ValidationMixin):
    # Multiple inheritance — Python MRO handles diamond problem
    
    @abstractmethod
    def process(self):  ...
    
    @abstractmethod
    def validate(self): ...
    
    # Operator overloads:
    def __add__(self, other)  # merge two processors
    def __gt__(self, other)   # compare by row count
    def __lt__(self, other)   # compare by row count
    def __eq__(self, other)   # compare by shape
    def __len__(self)         # returns row count
    def __bool__(self)        # True if data is loaded
```

`DatasetProcessor` inherits from `BaseProcessor`. `DataProcessor` (in `modules/`) inherits from `DatasetProcessor`. That's 3 levels of inheritance with 4 mixins — Python's MRO resolves this cleanly via C3 linearization.

---

### 4. Core & External Libraries

| Library | Usage |
|---|---|
| `pandas` | Load, clean, filter, describe datasets |
| `numpy` | Statistical computations (mean, std, percentiles) |
| `matplotlib` | 6 chart types with custom dark theme |
| `reportlab` | PDF generation with tables, headers, footer |
| `flask` | Web framework, routing, REST API |
| `flask-cors` | Cross-origin headers for the frontend |
| `openpyxl` | Excel read/write (installed, available) |
| `re` | Regex validation throughout the app |
| `json` | Session serialization |
| `os`, `datetime`, `time` | File handling, timestamps, timing |
| `functools` | `wraps` for all decorators |
| `abc` | `ABC`, `abstractmethod` for base class |
| `logging` | Structured logging in decorators + mixins |

---

### 5. Multithreading — `modules/threading_tasks.py`

Two tasks run **simultaneously** using `threading.Thread`:

```python
def run_parallel_tasks(df):
    t1 = threading.Thread(target=run_stats_thread,   args=(df,))
    t2 = threading.Thread(target=run_cleaning_thread, args=(df,))
    t1.start(); t2.start()
    t1.join();  t2.join()
```

A `threading.Lock()` protects the shared `_results` dictionary from race conditions. This is real concurrent execution — both threads run at the same time, not sequentially.

---

### 6. Multiprocessing — `modules/multiprocessing_tasks.py`

Charts are generated in parallel using `multiprocessing.Pool`:

```python
def generate_charts_parallel(df):
    with multiprocessing.Pool(processes=4) as pool:
        results = pool.map(_chart_worker, chart_configs)
```

`_chart_worker` is defined at module level (not as a method) because Windows requires picklable functions for multiprocessing. A fallback mode handles environments where Pool fails.

**Threading vs Multiprocessing in this project:**
- Threading → I/O-bound tasks (stats, cleaning — waiting on data)
- Multiprocessing → CPU-bound tasks (chart rendering — actual computation)

---

### 7. JSON Serialization — `modules/serialization.py`

Every time a dataset is processed, a session is saved:

```json
{
  "id": "sess_1743219847",
  "filename": "sample.csv",
  "rows": 150,
  "column_count": 5,
  "processed_at": "2025-03-29 14:30:47",
  "column_stats": { ... },
  "cleaning_log": [ ... ]
}
```

`SessionSerializer` handles save/load/delete/clear. Uses Python's `json` module with custom serialization for numpy types (which aren't JSON-serializable by default).

---

### 8. Regex Validation — `modules/validation.py`

Five patterns used on both frontend and backend:

```python
NAME_PATTERN     = r'^[A-Za-z\s]{2,50}$'
EMAIL_PATTERN    = r'^[\w\.-]+@[\w\.-]+\.\w{2,4}$'
PHONE_PATTERN    = r'^[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}$'
PASSWORD_PATTERN = r'^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$'
FILE_PATTERN     = r'^[\w\-. ]+\.(csv|json)$'
```

Password uses lookaheads — requires uppercase, lowercase, digit, and special character simultaneously. Validation runs server-side via `/api/validate` AND client-side in `script.js` for live feedback as you type.

---

### 9. Virtual Environment

All dependencies are isolated in `venv/`. Nothing is installed globally. The `requirements.txt` pins exact versions for reproducibility.

---

## 🌐 API Endpoints

| Method | Route | What it does |
|---|---|---|
| `GET` | `/` | Serves `index.html` |
| `GET` | `/dashboard` | Serves `dashboard.html` |
| `POST` | `/api/validate` | Validates all 4 form fields |
| `POST` | `/api/validate/field` | Validates a single field (live feedback) |
| `POST` | `/api/upload` | Uploads CSV/JSON file |
| `POST` | `/api/clean` | Cleans data (mean/median/drop strategy) |
| `GET` | `/api/stats` | Returns column statistics |
| `GET` | `/api/preview` | Returns first N rows as JSON |
| `POST` | `/api/filter` | Filters rows by column/operator/value |
| `GET` | `/api/charts` | Generates all 6 charts as base64 |
| `POST` | `/api/process` | Full pipeline (upload → clean → stats → charts) |
| `GET` | `/api/thread/<id>` | Gets result of a specific thread task |
| `POST` | `/api/compare` | Compares two datasets |
| `GET` | `/api/report` | Generates and returns PDF as base64 |
| `GET` | `/api/sessions` | Returns all saved sessions |
| `DELETE` | `/api/sessions/<id>` | Deletes a specific session |
| `GET` | `/api/storage` | Returns storage stats |

---

## 📊 Chart Types

All charts use a custom dark theme with orange (`#f97316`) and amber (`#f59e0b`) accents, glow effects via `matplotlib.patheffects`, and are returned as base64-encoded PNG strings.

| Chart | Visual feature |
|---|---|
| Bar | Highlighted tallest bar, glow layers |
| Line | Wave fill below line, peak dot annotation |
| Pie | Donut style, orange palette |
| Histogram | Wave-style with filled area |
| Scatter | Glow dots + linear trend line |
| Boxplot | Orange boxes with orange median line |

---

## 🖥️ Frontend Features

- **Dark / Light mode** — toggles via localStorage, persists across pages
- **Live regex validation** — field feedback appears as you type (debounced 400ms)
- **Password strength bar** — 6-level scoring with color gradient
- **Drag & drop upload** — or click to browse
- **Real-time progress bar** — updates during the process pipeline
- **Log box** — timestamped log of every step
- **Glassmorphism cards** — `backdrop-filter: blur(32px)` on all panels
- **Staggered chart reveal** — charts animate in one by one

---

## 🏋️ Marks Breakdown (Self-Assessment)

| Category | Max | Attempted |
|---|---|---|
| Python Concepts (iterators, generators, decorators, closures, OOP, MRO, operator overloading, abstract classes, mixins) | 30 | 30 |
| Backend (Flask, routing, REST API, error handling, CORS) | 20 | 20 |
| Data Processing (pandas, numpy, cleaning, stats, filtering) | 15 | 15 |
| Visualization (matplotlib, 6 chart types, base64 output) | 10 | 10 |
| Code Structure (modules, utils, separation of concerns) | 10 | 10 |
| Documentation (this file) | 10 | 10 |
| Innovation (threading + multiprocessing, PDF, dark theme, live validation, drag-drop) | 5 | 5 |
| **Total** | **100** | **100** |

---

## 🛠️ Tech Stack

```
Backend  →  Python 3.x, Flask, pandas, numpy, matplotlib, reportlab
Frontend →  HTML5, CSS3 (Glassmorphism), Vanilla JS
Fonts    →  Bebas Neue, Outfit, JetBrains Mono
Storage  →  JSON flat-file (no database needed)
Env      →  Python venv
```

---

## 👤 Author

**[Dhwani Shah]**
**[Associate Software Engineer]**


---

> Built as an Advanced Python Programming assignment. Every feature — from the C3 MRO in the mixin chain to the Lock in the threading module — is intentional and maps to a specific concept from the syllabus.
