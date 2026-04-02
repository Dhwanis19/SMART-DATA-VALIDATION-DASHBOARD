import re
from abc import ABC, abstractmethod
from utils.decorators import log_decorator

class BaseValidator(ABC):
    """Abstract base class for all validators."""

    @abstractmethod
    def validate(self, value: str) -> bool:
        pass

    @abstractmethod
    def error_message(self) -> str:
        pass


class NameValidator(BaseValidator):
    def validate(self, value: str) -> bool:
        return bool(re.match(r"^[A-Za-z\s]{2,50}$", value.strip()))

    def error_message(self) -> str:
        return "Name must be 2-50 alphabetic characters."


class EmailValidator(BaseValidator):
    def validate(self, value: str) -> bool:
        return bool(re.match(r"^[\w\.-]+@[\w\.-]+\.\w{2,}$", value.strip()))

    def error_message(self) -> str:
        return "Invalid email format."


class PhoneValidator(BaseValidator):
    def validate(self, value: str) -> bool:
        return bool(re.match(r"^(\+91)?[6-9]\d{9}$", value.strip()))

    def error_message(self) -> str:
        return "Phone must be a valid 10-digit Indian number."


class PasswordValidator(BaseValidator):
    def validate(self, value: str) -> bool:
        # At least 8 chars, one uppercase, one digit, one special char
        return bool(re.match(r"^(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$", value))

    def error_message(self) -> str:
        return "Password: 8+ chars, 1 uppercase, 1 digit, 1 special char."
 

@log_decorator
def validate_all(name, email, phone, password):
    """Validate all user inputs. Returns dict of errors."""
    validators = {
        "name":     (NameValidator(),     name),
        "email":    (EmailValidator(),    email),
        "phone":    (PhoneValidator(),    phone),
        "password": (PasswordValidator(), password),
    }
    errors = {}
    for field, (validator, value) in validators.items():
        if not validator.validate(value):
            errors[field] = validator.error_message()
    return errors
