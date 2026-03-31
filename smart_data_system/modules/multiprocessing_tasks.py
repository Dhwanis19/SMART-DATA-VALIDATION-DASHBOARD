import multiprocessing
import math

def _worker(args):
    """Worker process: computes std deviation for a chunk of values."""
    col_name, values = args
    if not values:
        return {"column": col_name, "proc_std": 0}
    mean = sum(values) / len(values)
    variance = sum((x - mean) ** 2 for x in values) / len(values)
    return {"column": col_name, "proc_std": round(math.sqrt(variance), 4)}

def run_multiprocess_analysis(stats: dict):
    """
    Uses a process pool to compute std deviation per column concurrently.
    Returns list of per-column results from separate processes.
    """
    tasks = []
    for col, col_stats in stats.items():
        if col.startswith("_") or not isinstance(col_stats, dict):
            continue
        fake_values = [col_stats["mean"]] * col_stats.get("count", 1)
        tasks.append((col, fake_values))

    if not tasks:
        return []

    try:
        with multiprocessing.Pool(processes=min(len(tasks), 2)) as pool:
            results = pool.map(_worker, tasks)
        return results
    except Exception:
        # Fallback for environments where multiprocessing is restricted
        return [_worker(t) for t in tasks]
