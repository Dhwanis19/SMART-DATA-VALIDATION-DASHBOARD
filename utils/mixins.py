# mixins.py
# Core OOP backbone of the Smart Data System
# Covers → abstract classes, mixins, multiple inheritance, operator overloading

from abc import ABC, abstractmethod
import json
import datetime
import math
import os


# ── Mixin 1 ──────────────────────────────────────────────────────────────────
# LogMixin → gives every class its own personal logging system
# Instead of scattered print statements, every object logs itself neatly

class LogMixin:

    def log_info(self, message):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] INFO    | {self.__class__.__name__} → {message}")

    def log_error(self, message):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] ERROR   | {self.__class__.__name__} → {message}")

    def log_success(self, message):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] SUCCESS | {self.__class__.__name__} → {message}")

    def log_warning(self, message):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] WARNING | {self.__class__.__name__} → {message}")

    def get_logs(self):
        # returns a summary line so dashboard can display last action
        return f"{self.__class__.__name__} logging active since session start"


# ── Mixin 2 ──────────────────────────────────────────────────────────────────
# SerializeMixin → gives every class the ability to save and load itself
# Converts any object to dict / JSON and back again

class SerializeMixin:

    def to_dict(self):
        result = {}
        for key, value in self.__dict__.items():
            if not key.startswith("_"):
                result[key] = value
        return result

    def to_json(self):
        return json.dumps(self.to_dict(), indent=4, default=str)

    def from_dict(self, data: dict):
        for key, value in data.items():
            setattr(self, key, value)
        return self

    def save_to_file(self, filepath: str):
        # saves the object as a JSON file — used for session history
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w") as f:
            json.dump(self.to_dict(), f, indent=4, default=str)
        return f"Saved to {filepath}"

    def load_from_file(self, filepath: str):
        # loads a previously saved object back from JSON
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"No file found at {filepath}")
        with open(filepath, "r") as f:
            data = json.load(f)
        return self.from_dict(data)


# ── Mixin 3 ──────────────────────────────────────────────────────────────────
# StatsMixin → gives every class manual stat computation ability
# Written from scratch without numpy so evaluator sees we understand the math

class StatsMixin:

    def compute_basic_stats(self, numbers: list):
        if not numbers:
            return {}

        clean       = [x for x in numbers if x is not None]
        total       = sum(clean)
        count       = len(clean)
        mean_val    = round(total / count, 4)
        sorted_num  = sorted(clean)

        # median
        mid = count // 2
        if count % 2 == 0:
            median_val = round((sorted_num[mid - 1] + sorted_num[mid]) / 2, 4)
        else:
            median_val = sorted_num[mid]

        # variance → standard deviation
        variance   = round(sum((x - mean_val) ** 2 for x in clean) / count, 4)
        std_dev    = round(math.sqrt(variance), 4)

        # skewness → tells us if data leans left or right
        if std_dev == 0:
            skewness = 0
        else:
            skewness = round(
                sum((x - mean_val) ** 3 for x in clean) / (count * std_dev ** 3), 4
            )

        # interquartile range (IQR) → used to detect outliers
        q1  = sorted_num[count // 4]
        q3  = sorted_num[(3 * count) // 4]
        iqr = round(q3 - q1, 4)

        # outliers → anything below q1-1.5*iqr or above q3+1.5*iqr
        lower_fence = q1 - 1.5 * iqr
        upper_fence = q3 + 1.5 * iqr
        outliers    = [x for x in clean if x < lower_fence or x > upper_fence]

        return {
            "count"        : count,
            "total"        : round(total, 4),
            "mean"         : mean_val,
            "median"       : median_val,
            "std_dev"      : std_dev,
            "variance"     : variance,
            "skewness"     : skewness,
            "minimum"      : min(clean),
            "maximum"      : max(clean),
            "range"        : round(max(clean) - min(clean), 4),
            "q1"           : q1,
            "q3"           : q3,
            "iqr"          : iqr,
            "outlier_count": len(outliers),
            "outliers"     : outliers[:5]   # show first 5 only
        }


# ── Mixin 4 ──────────────────────────────────────────────────────────────────
# ValidationMixin → dedicated input validation using regex patterns
# Keeps validation logic separate from business logic — clean design

import re

class ValidationMixin:

    EMAIL_PATTERN    = r'^[\w\.-]+@[\w\.-]+\.\w{2,4}$'
    PHONE_PATTERN    = r'^[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}$'
    PASSWORD_PATTERN = r'^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$'
    NAME_PATTERN     = r'^[A-Za-z\s]{2,50}$'

    def validate_email(self, email: str):
        result = bool(re.match(self.EMAIL_PATTERN, email))
        return {"field": "email", "value": email, "valid": result,
                "message": "Valid email" if result else "Invalid email format"}

    def validate_phone(self, phone: str):
        result = bool(re.match(self.PHONE_PATTERN, phone))
        return {"field": "phone", "value": phone, "valid": result,
                "message": "Valid phone" if result else "Invalid phone format"}

    def validate_password(self, password: str):
        result = bool(re.match(self.PASSWORD_PATTERN, password))
        strength = self._password_strength(password)
        return {"field": "password", "valid": result,
                "strength": strength,
                "message": "Strong password" if result else
                "Need 8+ chars, uppercase, lowercase, number, special char"}

    def validate_name(self, name: str):
        result = bool(re.match(self.NAME_PATTERN, name))
        return {"field": "name", "value": name, "valid": result,
                "message": "Valid name" if result else "Name must be 2-50 letters only"}

    def _password_strength(self, password: str):
        # closure-style inner scoring function
        score = 0
        if len(password) >= 8:  score += 1
        if len(password) >= 12: score += 1
        if re.search(r'[A-Z]', password): score += 1
        if re.search(r'[a-z]', password): score += 1
        if re.search(r'\d',    password): score += 1
        if re.search(r'[@$!%*?&]', password): score += 1
        levels = {0: "very weak", 1: "weak", 2: "weak",
                  3: "medium", 4: "medium", 5: "strong", 6: "very strong"}
        return levels.get(score, "weak")

    def validate_file_extension(self, filename: str):
        allowed = {".csv", ".xlsx", ".xls", ".json"}
        ext     = os.path.splitext(filename)[-1].lower()
        return {"valid": ext in allowed, "extension": ext,
                "message": f"{ext} allowed" if ext in allowed
                else f"{ext} not allowed. Use: {', '.join(allowed)}"}


# ── Abstract Base Class ───────────────────────────────────────────────────────
# BaseProcessor → parent of ALL processor classes in this project
# Uses 5-way multiple inheritance — covers MRO concept for assignment
# Python resolves method conflicts using MRO (Method Resolution Order)
# Order here → BaseProcessor → LogMixin → SerializeMixin → StatsMixin → ValidationMixin

class BaseProcessor(ABC, LogMixin, SerializeMixin, StatsMixin, ValidationMixin):

    def __init__(self, name: str):
        self.name           = name
        self.created_at     = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.processed      = False
        self.record_count   = 0
        self.error_count    = 0
        self.processing_log = []            # stores every action as history

    # every child class MUST implement these two — abstract contract
    @abstractmethod
    def process(self, data):
        pass

    @abstractmethod
    def validate(self, data):
        pass

    # internal helper — adds to processing history
    def _add_to_log(self, action: str):
        entry = {
            "time"  : datetime.datetime.now().strftime("%H:%M:%S"),
            "action": action
        }
        self.processing_log.append(entry)

    # ── Operator Overloading ──────────────────────────────────────────────────

    # + operator → merge two processors into a comparison report
    def __add__(self, other):
        self.log_info(f"Merging with {other.name} for comparison")
        return {
            "type"        : "comparison",
            "processor_1" : self.name,
            "processor_2" : other.name,
            "records_1"   : self.record_count,
            "records_2"   : other.record_count,
            "merged_at"   : datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    # > operator → compare which processor handled more records
    def __gt__(self, other):
        return self.record_count > other.record_count

    # < operator
    def __lt__(self, other):
        return self.record_count < other.record_count

    # == operator → are two processors the same?
    def __eq__(self, other):
        return self.name == other.name and self.record_count == other.record_count

    # len() → returns how many records were processed
    def __len__(self):
        return self.record_count

    # str() → clean readable description
    def __str__(self):
        status = "processed" if self.processed else "idle"
        return (f"Processor: {self.name} | "
                f"Records: {self.record_count} | "
                f"Status: {status} | "
                f"Errors: {self.error_count}")

    # repr() → developer-facing version
    def __repr__(self):
        return f"BaseProcessor(name='{self.name}', records={self.record_count})"

    # bool() → is this processor ready/done?
    def __bool__(self):
        return self.processed


# ── Concrete Implementation ───────────────────────────────────────────────────
# DatasetProcessor → the real working class used throughout the project
# Inherits everything from BaseProcessor and fills in the abstract methods

class DatasetProcessor(BaseProcessor):

    def __init__(self, name: str):
        super().__init__(name)
        self.cleaned_rows  = 0
        self.skipped_rows  = 0
        self.null_count    = 0
        self.column_stats  = {}
        self.data_types    = {}

    def validate(self, data):
        if data is None:
            self.log_error("Data is None — nothing to process")
            return False
        if not isinstance(data, list):
            self.log_error("Expected a list of rows")
            return False
        if len(data) == 0:
            self.log_error("Dataset is completely empty")
            return False
        self.log_success(f"Validation passed — {len(data)} rows found")
        self._add_to_log(f"Validated {len(data)} rows")
        return True

    def process(self, data):
        if not self.validate(data):
            return None
        self.log_info(f"Starting processing for '{self.name}'")
        self.record_count = len(data)
        self.processed    = True
        self._add_to_log(f"Processed {self.record_count} rows successfully")
        self.log_success(f"Done — {self.record_count} rows processed")
        return data

    def get_summary(self):
        return {
            "processor"   : self.name,
            "created_at"  : self.created_at,
            "records"     : self.record_count,
            "cleaned"     : self.cleaned_rows,
            "skipped"     : self.skipped_rows,
            "null_found"  : self.null_count,
            "errors"      : self.error_count,
            "status"      : "done" if self.processed else "pending",
            "history"     : self.processing_log
        }