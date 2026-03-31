#his file is the security guard of the entire project. Every single thing a user types — name, email, phone, password, uploaded file — gets checked here using regex patterns before anything else happens
import re
import os
import datetime
from utils.decorators import log_decorator, timer_decorator, error_handler


class InputValidator:


    PATTERNS = {
        "email"    : r'^[\w\.-]+@[\w\.-]+\.\w{2,4}$',
        "phone"    : r'^[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}$',
        "password" : r'^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$',
        "name"     : r'^[A-Za-z\s]{2,50}$',
        "filename" : r'^[\w\-. ]+\.(csv|xlsx|xls|json)$'
    }

    ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls", ".json"}
    MAX_FILE_SIZE_MB   = 16


    @log_decorator
    @error_handler
    def validate_name(self, name: str):
        name    = name.strip()
        is_valid = bool(re.match(self.PATTERNS["name"], name))
        return {
            "field"  : "name",
            "value"  : name,
            "valid"  : is_valid,
            "message": "Valid name" if is_valid else
                       "Name must be 2-50 letters only, no numbers or symbols"
        }


    @log_decorator
    @error_handler
    def validate_email(self, email: str):
        email    = email.strip().lower()
        is_valid = bool(re.match(self.PATTERNS["email"], email))
        return {
            "field"  : "email",
            "value"  : email,
            "valid"  : is_valid,
            "message": "Valid email address" if is_valid else
                       "Invalid email — use format like name@example.com"
        }


    @log_decorator
    @error_handler
    def validate_phone(self, phone: str):
        phone    = phone.strip()
        is_valid = bool(re.match(self.PATTERNS["phone"], phone))
        return {
            "field"  : "phone",
            "value"  : phone,
            "valid"  : is_valid,
            "message": "Valid phone number" if is_valid else
                       "Invalid phone — use format like +91-9876543210"
        }


    @log_decorator
    @error_handler
    def validate_password(self, password: str):
        is_valid = bool(re.match(self.PATTERNS["password"], password))
        strength = self._check_strength(password)
        return {
            "field"   : "password",
            "valid"   : is_valid,
            "strength": strength,
            "message" : "Strong password!" if is_valid else
                        "Need 8+ chars, uppercase, lowercase, number and special character (@$!%*?&)"
        }


    @log_decorator
    @error_handler
    def validate_file(self, filename: str, filesize_bytes: int = 0):
        ext       = os.path.splitext(filename)[-1].lower()
        name_ok   = bool(re.match(self.PATTERNS["filename"], filename))
        ext_ok    = ext in self.ALLOWED_EXTENSIONS
        size_mb   = round(filesize_bytes / (1024 * 1024), 2)
        size_ok   = size_mb <= self.MAX_FILE_SIZE_MB

        is_valid  = ext_ok and size_ok

        return {
            "field"    : "file",
            "filename" : filename,
            "extension": ext,
            "size_mb"  : size_mb,
            "valid"    : is_valid,
            "message"  : f"Valid file ({ext}, {size_mb}MB)" if is_valid else
                         f"Invalid — allowed: CSV/Excel/JSON under {self.MAX_FILE_SIZE_MB}MB"
        }


    @log_decorator
    @error_handler
    def validate_all(self, name: str, email: str, phone: str, password: str):
        # runs all validations at once and returns a full report
        results = {
            "name"    : self.validate_name(name),
            "email"   : self.validate_email(email),
            "phone"   : self.validate_phone(phone),
            "password": self.validate_password(password),
        }

        all_valid = all(v["valid"] for v in results.values())

        return {
            "all_valid"  : all_valid,
            "checked_at" : datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "results"    : results,
            "summary"    : f"{sum(v['valid'] for v in results.values())}/4 fields passed"
        }


    def _check_strength(self, password: str):
        score = 0
        if len(password) >= 8:            score += 1
        if len(password) >= 12:           score += 1
        if re.search(r'[A-Z]', password): score += 1
        if re.search(r'[a-z]', password): score += 1
        if re.search(r'\d',    password): score += 1
        if re.search(r'[@$!%*?&]', password): score += 1

        levels = {
            0: "very weak",
            1: "weak",
            2: "weak",
            3: "medium",
            4: "medium",
            5: "strong",
            6: "very strong"
        }
        return levels.get(score, "weak")