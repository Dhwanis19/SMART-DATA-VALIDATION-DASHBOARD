import threading
import time

results_store = {}
lock = threading.Lock()

def _compute_task(col_name, values, task_id):
    """Worker thread: computes basic stats for one column."""
    time.sleep(0.05)  # Simulate work
    total = sum(values)
    mean = total / len(values) if values else 0
    with lock:
        results_store[task_id] = {
            "column": col_name,
            "thread_mean": round(mean, 4),
            "thread_count": len(values),
        }

def run_threaded_analysis(stats: dict):
    """
    Spawns one thread per numeric column to compute stats concurrently.
    Returns list of per-column thread results.
    """
    threads = []
    results_store.clear()

    for i, (col, col_stats) in enumerate(stats.items()):
        if col.startswith("_") or not isinstance(col_stats, dict):
            continue
        # Simulate value list from mean/count
        fake_values = [col_stats["mean"]] * col_stats.get("count", 1)
        t = threading.Thread(target=_compute_task, args=(col, fake_values, i))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    return list(results_store.values())
