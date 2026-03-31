import time
import functools
import datetime

def log_decorator(func):
    """Logging decorator that records function calls with timestamps."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[LOG] {timestamp} - Calling: {func.__name__}")
        result = func(*args, **kwargs)
        print(f"[LOG] {timestamp} - Completed: {func.__name__}")
        return result
    return wrapper

def timer_decorator(func):
    """Timing decorator that measures execution time."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = round(time.time() - start, 4)
        print(f"[TIMER] {func.__name__} took {elapsed}s")
        return result
    return wrapper

def validate_input(func):
    """Decorator to validate that inputs are not empty."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        for arg in args:
            if isinstance(arg, str) and not arg.strip():
                raise ValueError("Input cannot be empty.")
        return func(*args, **kwargs)
    return wrapper
