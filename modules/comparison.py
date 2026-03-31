# Compares two datasets side by side
# Shows differences in shape, stats, and column values

import datetime
import numpy as np
import pandas as pd
from utils.decorators import log_decorator, timer_decorator, error_handler

class DatasetComparator:

    def __init__(self):
        self.df1       = None
        self.df2       = None
        self.name1     = ""
        self.name2     = ""

    #load both the datasets
    @log_decorator
    @error_handler
    def load_datasets(self, df1: pd.DataFrame, name1: str,
                            df2: pd.DataFrame, name2: str):
        self.df1   = df1
        self.df2   = df2
        self.name1 = name1
        self.name2 = name2
        return {"success": True, "message": "Both datasets loaded for comparison"}

#compare shape
    @log_decorator
    @error_handler
    def compare_shape(self):
        if self.df1 is None or self.df2 is None:
            return {"error": "Load both datasets first"}

        return {
            "success": True,
            "shape": {
                self.name1: {"rows": len(self.df1), "columns": len(self.df1.columns)},
                self.name2: {"rows": len(self.df2), "columns": len(self.df2.columns)},
            },
            "difference": {
                "rows"   : len(self.df1) - len(self.df2),
                "columns": len(self.df1.columns) - len(self.df2.columns)
            }
        }

    #  Compare Columns

    @log_decorator
    @error_handler
    def compare_columns(self):
        if self.df1 is None or self.df2 is None:
            return {"error": "Load both datasets first"}

        cols1 = set(self.df1.columns)
        cols2 = set(self.df2.columns)

        return {
            "success"       : True,
            "common_columns": list(cols1 & cols2),
            "only_in_first" : list(cols1 - cols2),
            "only_in_second": list(cols2 - cols1),
            "total_common"  : len(cols1 & cols2)
        }
#compare stats
    @log_decorator
    @timer_decorator
    @error_handler
    def compare_statistics(self):
        if self.df1 is None or self.df2 is None:
            return {"error": "Load both datasets first"}

        col_compare = self.compare_columns()
        common      = col_compare.get("common_columns", [])

        if not common:
            return {"error": "No common columns to compare"}

        comparison = {}

        for col in common:
            # only compare numeric columns
            try:
                vals1 = pd.to_numeric(self.df1[col], errors='coerce').dropna().tolist()
                vals2 = pd.to_numeric(self.df2[col], errors='coerce').dropna().tolist()

                if not vals1 or not vals2:
                    continue

                comparison[col] = {
                    self.name1: {
                        "mean"  : round(float(np.mean(vals1)), 4),
                        "median": round(float(np.median(vals1)), 4),
                        "std"   : round(float(np.std(vals1)), 4),
                        "min"   : round(float(np.min(vals1)), 4),
                        "max"   : round(float(np.max(vals1)), 4),
                    },
                    self.name2: {
                        "mean"  : round(float(np.mean(vals2)), 4),
                        "median": round(float(np.median(vals2)), 4),
                        "std"   : round(float(np.std(vals2)), 4),
                        "min"   : round(float(np.min(vals2)), 4),
                        "max"   : round(float(np.max(vals2)), 4),
                    },
                    "mean_diff": round(abs(np.mean(vals1) - np.mean(vals2)), 4)
                }

            except Exception:
                continue

        return {
            "success"   : True,
            "compared"  : len(comparison),
            "comparison": comparison
        }
#full compared report
    @log_decorator
    @error_handler
    def full_report(self):
        return {
            "success"   : True,
            "generated" : datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "datasets"  : [self.name1, self.name2],
            "shape"     : self.compare_shape(),
            "columns"   : self.compare_columns(),
            "statistics": self.compare_statistics()
        }