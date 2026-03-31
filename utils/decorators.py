import time # how long it takes
import functools # for  decoration
import logging #printing professional log messages
import os

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Deco 1 - logs when any function starts and finishes
def log_decorator(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.info(f"Starting: {func.__name__}")
        result = func(*args, **kwargs)
        logger.info(f"Completed: {func.__name__}")
        return result
    return wrapper

# Deco 2 - measures how long any function takes
def timer_decorator(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = round(time.time() - start, 4)
        logger.info(f"{func.__name__} took {elapsed}s")
        return result
    return wrapper

# Deco 3 - security guard, rejects None values
def validate_input(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        for arg in args:
            if arg is None:
                raise ValueError(f"None value passed to {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

# Deco 4 - catches crashes, returns clean JSON error
def error_handler(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(f"Error in {func.__name__}: {str(e)}")
            return {"error": str(e), "function": func.__name__}
    return wrapper

# Deco 5 - CLOSURE concept, limits how many times a function can run
def rate_limiter(max_calls):        # max_calls is captured in closure
    def decorator(func):
        calls = [0]                 # list used so closure can modify it
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            if calls[0] >= max_calls:
                logger.warning(f"{func.__name__} rate limit reached ({max_calls} calls)")
                return {"error": f"Rate limit of {max_calls} calls exceeded"}
            calls[0] += 1
            logger.info(f"{func.__name__} call #{calls[0]} of {max_calls}")
            return func(*args, **kwargs)
        return wrapper
    return decorator

# Deco 6 - CLOSURE concept, caches results so same input isn't processed twice
def cache_result(func):
    cache = {}                      # this dict lives in the closure memory
    @functools.wraps(func)
    def wrapper(*args):
        if args in cache:
            logger.info(f"{func.__name__} returning CACHED result for {args}")
            return cache[args]
        result = func(*args)
        cache[args] = result        # save result in closure
        logger.info(f"{func.__name__} result cached")
        return result
    return wrapper