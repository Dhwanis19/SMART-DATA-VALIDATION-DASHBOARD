# Supports CSV and JSON file formats as required
# Uses pandas + numpy for all data operations

import os
import json
import datetime
import numpy as np
import pandas as pd
from utils.decorators import log_decorator, timer_decorator, error_handler
from utils.mixins import DatasetProcessor
from utils.generators import missing_value_generator, numeric_column_generator


class DataProcessor(DatasetProcessor):

    def __init__(self):
        super().__init__(name="MainDataProcessor")
        self.df           = None
        self.filename     = ""
        self.upload_time  = ""
        self.cleaning_log = []


    # reads CSV or JSON and converts it into a pandas dataframe

    @log_decorator
    @timer_decorator
    @error_handler
    def load_file(self, filepath: str):
        if not os.path.exists(filepath):
            return {"error": f"File not found: {filepath}"}

        ext = os.path.splitext(filepath)[-1].lower()

        if ext == ".csv":
            self.df = pd.read_csv(filepath, encoding='utf-8-sig')
        elif ext == ".json":
            self.df = pd.read_json(filepath)
        else:
            return {"error": "Only CSV and JSON files are supported"}

        self.filename     = os.path.basename(filepath)
        self.upload_time  = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.record_count = len(self.df)

        self.log_success(
            f"Loaded '{self.filename}' — "
            f"{self.df.shape[0]} rows, {self.df.shape[1]} columns"
        )

        return {
            "success" : True,
            "filename": self.filename,
            "rows"    : self.df.shape[0],
            "columns" : list(self.df.columns),
            "shape"   : list(self.df.shape)
        }

    def validate(self, data):
        if data is None or len(data) == 0:
            self.log_error("Empty data — nothing to process")
            return False
        self.log_success("Validation passed")
        return True

    @log_decorator
    @timer_decorator
    def process(self, data):
        if not self.validate(data):
            return None
        self.processed    = True
        self.record_count = len(data)
        self.log_success(f"Processed {self.record_count} records")
        return data

    # ── Clean Data
    # removes duplicates, fills missing values, fixes data types

    @log_decorator
    @timer_decorator
    @error_handler
    def clean_data(self, strategy: str = "mean"):
        if self.df is None:
            return {"error": "No file loaded yet"}

        original_rows     = len(self.df)
        self.cleaning_log = []

        # step 1 — remove duplicate rows
        dupes = self.df.duplicated().sum()
        if dupes > 0:
            self.df = self.df.drop_duplicates()
            self.cleaning_log.append(f"Removed {dupes} duplicate rows")

        # step 2 — use our generator to find rows with missing values
        data_as_list = self.df.to_dict(orient="records")
        missing_rows = list(missing_value_generator(data_as_list))
        if missing_rows:
            self.cleaning_log.append(
                f"Found {len(missing_rows)} rows with missing values"
            )

        # step 3 — fill or drop missing values based on strategy
        numeric_cols = self.df.select_dtypes(include=np.number).columns

        if strategy == "mean":
            for col in numeric_cols:
                self.df[col] = self.df[col].fillna(
                    round(self.df[col].mean(), 4)
                )
            self.cleaning_log.append("Filled missing numbers with column mean")

        elif strategy == "median":
            for col in numeric_cols:
                self.df[col] = self.df[col].fillna(
                    round(self.df[col].median(), 4)
                )
            self.cleaning_log.append("Filled missing numbers with column median")

        elif strategy == "drop":
            before    = len(self.df)
            self.df   = self.df.dropna()
            dropped   = before - len(self.df)
            self.cleaning_log.append(f"Dropped {dropped} rows with missing values")

        # step 4 — fill empty text columns with Unknown
        text_cols = self.df.select_dtypes(include="object").columns
        for col in text_cols:
            self.df[col] = self.df[col].fillna("Unknown")

        # step 5 — auto fix data types
        for col in self.df.columns:
            self.df[col] = pd.to_numeric(self.df[col], errors='ignore')

        self.cleaned_rows = original_rows - len(self.df)
        self.log_success("Cleaning complete")

        return {
            "success"      : True,
            "original_rows": original_rows,
            "cleaned_rows" : len(self.df),
            "removed_rows" : self.cleaned_rows,
            "strategy"     : strategy,
            "actions"      : self.cleaning_log
        }

    # ── Compute Statistics ────────────────────────────────────────────────────
    # generates KPI numbers shown on the dashboard

    @log_decorator
    @timer_decorator
    @error_handler
    def compute_statistics(self):
        if self.df is None:
            return {"error": "No data loaded"}

        stats        = {}
        numeric_cols = self.df.select_dtypes(include=np.number).columns

        for col in numeric_cols:
            col_data = self.df[col].dropna().tolist()
            if not col_data:
                continue

            # manual stats from our StatsMixin
            basic = self.compute_basic_stats(col_data)

            # numpy stats on top for extra accuracy
            stats[col] = {
                **basic,
                "numpy_mean"  : round(float(np.mean(col_data)), 4),
                "numpy_std"   : round(float(np.std(col_data)), 4),
                "percentile25": round(float(np.percentile(col_data, 25)), 4),
                "percentile75": round(float(np.percentile(col_data, 75)), 4),
                "null_count"  : int(self.df[col].isnull().sum()),
                "null_pct"    : round(
                    self.df[col].isnull().sum() / len(self.df) * 100, 2
                )
            }

        self.log_success(f"Stats computed for {len(stats)} columns")

        return {
            "success"     : True,
            "filename"    : self.filename,
            "total_rows"  : len(self.df),
            "total_cols"  : len(self.df.columns),
            "numeric_cols": len(numeric_cols),
            "column_stats": stats
        }

    # ── Get Preview ───────────────────────────────────────────────────────────
    # returns first 10 rows for the dashboard table

    @log_decorator
    @error_handler
    def get_preview(self, rows: int = 10):
        if self.df is None:
            return {"error": "No data loaded"}

        preview = self.df.head(rows).fillna("").to_dict(orient="records")

        return {
            "success"   : True,
            "preview"   : preview,
            "columns"   : list(self.df.columns),
            "total_rows": len(self.df),
            "showing"   : min(rows, len(self.df))
        }

    # ── Filter Data ───────────────────────────────────────────────────────────
    # lets user filter rows by column and condition

    @log_decorator
    @error_handler
    def filter_data(self, column: str, value: str, operator: str = "equals"):
        if self.df is None:
            return {"error": "No data loaded"}
        if column not in self.df.columns:
            return {"error": f"Column '{column}' not found in dataset"}

        original = len(self.df)

        if operator == "equals":
            filtered = self.df[
                self.df[column].astype(str) == str(value)
            ]
        elif operator == "contains":
            filtered = self.df[
                self.df[column].astype(str).str.contains(
                    str(value), case=False, na=False
                )
            ]
        elif operator == "greater":
            filtered = self.df[
                pd.to_numeric(self.df[column], errors='coerce') > float(value)
            ]
        elif operator == "less":
            filtered = self.df[
                pd.to_numeric(self.df[column], errors='coerce') < float(value)
            ]
        else:
            return {"error": f"Unknown operator '{operator}'"}

        result = filtered.fillna("").to_dict(orient="records")
        self.log_success(f"Filter: {len(result)} of {original} rows returned")

        return {
            "success"      : True,
            "column"       : column,
            "operator"     : operator,
            "value"        : value,
            "total_rows"   : original,
            "filtered_rows": len(result),
            "data"         : result
        }

    # ── Full Summary ──────────────────────────────────────────────────────────
    # builds the complete session object saved to datasets.json

    @error_handler
    def get_full_summary(self):
        if self.df is None:
            return {"error": "No data loaded"}

        return {
            "id"          : f"session_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "filename"    : self.filename,
            "uploaded_at" : self.upload_time,
            "rows"        : len(self.df),
            "columns"     : list(self.df.columns),
            "column_count": len(self.df.columns),
            "cleaning_log": self.cleaning_log,
            "null_counts" : self.df.isnull().sum().to_dict(),
            "dtypes"      : {
                col: str(dtype)
                for col, dtype in self.df.dtypes.items()
            },
            "processed_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }