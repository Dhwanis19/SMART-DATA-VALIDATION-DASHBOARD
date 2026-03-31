# generators.py
# Generators use "yield" to pause and hand over one value at a time
# instead of loading everything into memory at once
# Perfect for large datasets — saves memory and speeds up processing

import os
import csv
import json
import datetime
import math

def chunk_generator(data: list, chunk_size: int = 100):
    if not data:
        return

    total_chunks = math.ceil(len(data) / chunk_size)

    for i in range(0, len(data), chunk_size):
        chunk     = data[i : i + chunk_size]
        chunk_num = (i // chunk_size) + 1

        yield {
            "chunk_number" : chunk_num,
            "total_chunks" : total_chunks,
            "data"         : chunk,
            "size"         : len(chunk),
            "progress_pct" : round((chunk_num / total_chunks) * 100, 1)
        }

def csv_row_generator(filepath: str):
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader  = csv.DictReader(f)
        row_num = 0

        for row in reader:
            row_num += 1
            yield {
                "row_number" : row_num,
                "data"       : dict(row)
            }

def missing_value_generator(data: list):
    if not data:
        return

    for row_index, row in enumerate(data):
        missing_fields = []

        for col, val in row.items():
            if val is None or str(val).strip() == "" or str(val).lower() == "nan":
                missing_fields.append(col)

        # only yield rows that actually have something missing
        if missing_fields:
            yield {
                "row_index"      : row_index,
                "row_data"       : row,
                "missing_fields" : missing_fields,
                "missing_count"  : len(missing_fields)
            }



def numeric_column_generator(data: list):
    if not data or not isinstance(data[0], dict):
        return

    columns = data[0].keys()

    for col in columns:
        raw_values = [
            row.get(col) for row in data
            if row.get(col) not in (None, "")
        ]

        # try converting each value to float
        numeric_values = []
        for val in raw_values:
            try:
                numeric_values.append(float(val))
            except (ValueError, TypeError):
                pass

        # only yield if majority of values are numeric
        if len(numeric_values) >= len(raw_values) * 0.5 and len(numeric_values) > 0:
            yield {
                "column" : col,
                "values" : numeric_values,
                "count"  : len(numeric_values),
                "min"    : min(numeric_values),
                "max"    : max(numeric_values),
                "mean"   : round(sum(numeric_values) / len(numeric_values), 4)
            }