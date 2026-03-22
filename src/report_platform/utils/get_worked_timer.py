import time
from functools import wraps
import logging

log = logging.getLogger("timer")

def get_worked_timer(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()  # Наиболее точный таймер
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        execution_time = end_time - start_time
        log.info(f"Функция {func.__name__} выполнилась за {execution_time:.6f} секунд")
        func.last_execution_time = f'{execution_time:.3f}'
        return result
    return wrapper
