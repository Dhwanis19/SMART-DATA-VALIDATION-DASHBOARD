# iterators.py
# Custom iterators for the Smart Data System
# Instead of loading entire datasets into memory at once,
# these iterators process data one piece at a time — memory efficient!

import os
import csv
import json
import datetime


# ── Iterator 1 ───────────────────────────────────────────────────────────────
# DatasetIterator → walks through any list row by row
# Like flipping pages of a book — one page at a time, never the whole book

class DatasetIterator:

    def __init__(self, data: list, label: str = "dataset"):
        self.data        = data
        self.label       = label
        self.index       = 0
        self.total       = len(data)
        self.start_time  = datetime.datetime.now()

    # __iter__ makes this object usable in a for loop
    def __iter__(self):
        self.index = 0          # reset to beginning each time
        return self

    # __next__ defines what happens at each step of the loop
    def __next__(self):
        if self.index >= self.total:
            raise StopIteration     # tells Python "we're done here"
        row        = self.data[self.index]
        self.index += 1
        return row

    # __len__ → lets you do len(iterator)
    def __len__(self):
        return self.total

    # __repr__ → clean description
    def __repr__(self):
        return f"DatasetIterator(label='{self.label}', total={self.total}, current={self.index})"

    def progress(self):
        # returns how far through the dataset we are as a percentage
        if self.total == 0:
            return 0
        return round((self.index / self.total) * 100, 1)

    def remaining(self):
        return self.total - self.index

    def reset(self):
        self.index = 0
        return self

    def peek(self):
        # look at the next item without moving forward
        if self.index < self.total:
            return self.data[self.index]
        return None

    def skip(self, n: int):
        # jump ahead n rows — useful for skipping headers or bad rows
        self.index = min(self.index + n, self.total)
        return self


# ── Iterator 2 ───────────────────────────────────────────────────────────────
# FilteredIterator → walks through data but skips rows that fail a condition
# Like a bouncer — only lets certain rows through

class FilteredIterator:

    def __init__(self, data: list, condition):
        # condition is a function — example: lambda row: row['age'] > 18
        self.data       = data
        self.condition  = condition
        self.index      = 0
        self.passed     = 0
        self.skipped    = 0

    def __iter__(self):
        self.index   = 0
        self.passed  = 0
        self.skipped = 0
        return self

    def __next__(self):
        # keep moving until we find a row that passes the condition
        while self.index < len(self.data):
            row        = self.data[self.index]
            self.index += 1
            if self.condition(row):
                self.passed += 1
                return row
            else:
                self.skipped += 1
        raise StopIteration

    def get_report(self):
        return {
            "total_checked" : self.passed + self.skipped,
            "rows_passed"   : self.passed,
            "rows_skipped"  : self.skipped,
            "pass_rate"     : round(
                (self.passed / (self.passed + self.skipped)) * 100, 1
            ) if (self.passed + self.skipped) > 0 else 0
        }


# ── Iterator 3 ───────────────────────────────────────────────────────────────
# CSVFileIterator → reads a CSV file line by line without loading it all
# Perfect for huge files — reads one row, processes it, moves on

class CSVFileIterator:

    def __init__(self, filepath: str):
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"CSV file not found: {filepath}")
        self.filepath   = filepath
        self.file       = None
        self.reader     = None
        self.row_number = 0
        self.headers    = []

    def __iter__(self):
        self.file       = open(self.filepath, 'r', encoding='utf-8-sig')
        self.reader     = csv.DictReader(self.file)
        self.headers    = self.reader.fieldnames or []
        self.row_number = 0
        return self

    def __next__(self):
        try:
            row = next(self.reader)
            self.row_number += 1
            return dict(row)
        except StopIteration:
            self.file.close()       # always close the file when done!
            raise StopIteration

    def __repr__(self):
        return f"CSVFileIterator(file='{self.filepath}', row={self.row_number})"


# ── Iterator 4 ───────────────────────────────────────────────────────────────
# ColumnIterator → instead of rows, this iterates through COLUMNS
# Useful when we want to compute stats for each column one at a time

class ColumnIterator:

    def __init__(self, data: list):
        if not data:
            self.columns = []
        else:
            self.columns = list(data[0].keys()) if isinstance(data[0], dict) else []
        self.data        = data
        self.col_index   = 0

    def __iter__(self):
        self.col_index = 0
        return self

    def __next__(self):
        if self.col_index >= len(self.columns):
            raise StopIteration

        col_name = self.columns[self.col_index]
        self.col_index += 1

        # collect all values for this column
        values = []
        for row in self.data:
            val = row.get(col_name)
            if val is not None and val != "":
                try:
                    values.append(float(val))
                except (ValueError, TypeError):
                    pass    # skip non-numeric values

        return {
            "column"        : col_name,
            "numeric_count" : len(values),
            "values"        : values,
            "is_numeric"    : len(values) > 0
        }

    def __len__(self):
        return len(self.columns)

    def __repr__(self):
        return f"ColumnIterator(columns={self.columns}, current={self.col_index})"


# ── Iterator 5 ───────────────────────────────────────────────────────────────
# BatchIterator → groups rows into batches for multiprocessing
# Instead of sending 10000 rows to one process, split into batches of 100

class BatchIterator:

    def __init__(self, data: list, batch_size: int = 100):
        self.data        = data
        self.batch_size  = batch_size
        self.index       = 0
        self.batch_num   = 0
        self.total_batch = math.ceil(len(data) / batch_size) if data else 0

    def __iter__(self):
        self.index     = 0
        self.batch_num = 0
        return self

    def __next__(self):
        if self.index >= len(self.data):
            raise StopIteration

        batch           = self.data[self.index : self.index + self.batch_size]
        self.index     += self.batch_size
        self.batch_num += 1

        return {
            "batch_number" : self.batch_num,
            "total_batches": self.total_batch,
            "size"         : len(batch),
            "data"         : batch
        }

    def __len__(self):
        return self.total_batch

    def __repr__(self):
        return (f"BatchIterator(batch_size={self.batch_size}, "
                f"total_batches={self.total_batch})")


import math