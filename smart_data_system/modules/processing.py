import numpy as np
import pandas as pd
import io
import json
import math
from abc import ABC, abstractmethod
from utils.decorators import timer_decorator, log_decorator
from utils.mixins import TimestampMixin, RepresentationMixin
from utils.iterators import DatasetIterator
from utils.generators import chunk_generator, stats_generator


class BaseProcessor(ABC):
    """Abstract base class for data processors."""

    @abstractmethod
    def process(self, data):
        pass

    @abstractmethod
    def summary(self):
        pass


class DataProcessor(BaseProcessor, TimestampMixin, RepresentationMixin):
    """
    Main data processor implementing multiple inheritance.
    Inherits from BaseProcessor (abstract), TimestampMixin, RepresentationMixin.
    """

    def __init__(self, raw_data: str, file_type: str = "csv"):
        self.file_type = file_type
        self.df = None
        self.stats = {}
        self.set_timestamps()
        self._load(raw_data)

    def _load(self, raw_data: str):
        try:
            if self.file_type == "csv":
                self.df = pd.read_csv(io.StringIO(raw_data))
            else:
                records = json.loads(raw_data)
                self.df = pd.DataFrame(records)
        except Exception as e:
            raise ValueError(f"Failed to load data: {e}")

    @timer_decorator
    @log_decorator
    def process(self, data=None):
        """Compute statistics on numeric columns."""
        numeric_df = self.df.select_dtypes(include=[np.number])
        if numeric_df.empty:
            self.stats = {"error": "No numeric columns found."}
            return self.stats

        self.stats = {}
        for col in numeric_df.columns:
            values = numeric_df[col].dropna().tolist()
            self.stats[col] = {
                "mean":   round(float(np.mean(values)), 4),
                "median": round(float(np.median(values)), 4),
                "std":    round(float(np.std(values)), 4),
                "min":    round(float(np.min(values)), 4),
                "max":    round(float(np.max(values)), 4),
                "count":  len(values),
            }

        # Demonstrate generator usage
        first_col = list(numeric_df.columns)[0]
        gen = stats_generator(numeric_df[first_col].dropna().tolist())
        running = [next(gen) for _ in range(min(5, len(numeric_df)))]
        self.stats["_running_sample"] = running

        # Demonstrate iterator usage
        iterator = DatasetIterator(self.df.head(5).to_dict("records"))
        sample_rows = [row for row in iterator]
        self.stats["_sample_rows"] = sample_rows

        # Demonstrate chunk generator
        all_rows = self.df.to_dict("records")
        chunks = list(chunk_generator(all_rows, chunk_size=max(1, len(all_rows) // 3)))
        self.stats["_chunk_count"] = len(chunks)

        self.update_timestamp()
        return self.stats

    def summary(self):
        return {
            "columns": list(self.df.columns),
            "rows": len(self.df),
            "stats": self.stats,
        }

    def get_chart_data(self):
        """Return data suitable for Chart.js bar/line charts."""
        numeric_df = self.df.select_dtypes(include=[np.number])
        chart = {}
        for col in numeric_df.columns:
            values = numeric_df[col].dropna().tolist()
            chart[col] = {
                "labels": list(range(1, len(values) + 1)),
                "values": [round(v, 4) for v in values],
                "mean":   round(float(np.mean(values)), 4),
            }
        return chart

    # Operator overloading: add two DataProcessors' row counts
    def __add__(self, other):
        if isinstance(other, DataProcessor):
            return len(self.df) + len(other.df)
        return NotImplemented

    def __len__(self):
        return len(self.df) if self.df is not None else 0
