# Threading lets us run multiple tasks at the same time
# Like scrolling instagram feed and talking over a call
# We use it here to process dataset statistics in the background

import threading
import time
import datetime
from utils.decorators import log_decorator, error_handler
#results are stored here
_results = {}
_lock    = threading.Lock()
# runs statistics in a background thread

def run_stats_thread(processor, thread_id: str = "stats"):
    def task():
        with _lock:
            _results[thread_id] = {"status": "running", "started_at": datetime.datetime.now().strftime("%H:%M:%S")}

        result = processor.compute_statistics()

        with _lock:
            _results[thread_id] = {
                "status"      : "done",
                "result"      : result,
                "finished_at" : datetime.datetime.now().strftime("%H:%M:%S")
            }

    thread = threading.Thread(target=task, name=f"StatsThread-{thread_id}")
    thread.daemon = True    # thread dies automatically when main app closes
    thread.start()
    return {"success": True, "thread_id": thread_id, "message": "Stats running in background"}


#  runs data cleaning in a background thread

def run_cleaning_thread(processor, strategy: str = "mean", thread_id: str = "clean"):
    def task():
        with _lock:
            _results[thread_id] = {"status": "running"}

        result = processor.clean_data(strategy)

        with _lock:
            _results[thread_id] = {
                "status"      : "done",
                "result"      : result,
                "finished_at" : datetime.datetime.now().strftime("%H:%M:%S")
            }

    thread = threading.Thread(target=task, name=f"CleanThread-{thread_id}")
    thread.daemon = True
    thread.start()
    return {"success": True, "thread_id": thread_id, "message": "Cleaning running in background"}


#  runs multiple tasks together at the same time

def run_parallel_tasks(processor):
    threads = []
    task_ids = ["stats_parallel", "clean_parallel"]

    def stats_task():
        result = processor.compute_statistics()
        with _lock:
            _results["stats_parallel"] = {"status": "done", "result": result}

    def clean_task():
        result = processor.clean_data("mean")
        with _lock:
            _results["clean_parallel"] = {"status": "done", "result": result}

    # create both threads
    t1 = threading.Thread(target=stats_task, name="ParallelStats")
    t2 = threading.Thread(target=clean_task, name="ParallelClean")

    t1.daemon = True
    t2.daemon = True
    # start both at the same time
    t1.start()
    t2.start()

    # wait for both to finish
    t1.join()
    t2.join()

    return {
        "success" : True,
        "message" : "Both tasks completed in parallel",
        "results" : {k: _results.get(k) for k in task_ids}
    }


#  Check Result — Flask calls this to get thread output

def get_thread_result(thread_id: str):
    with _lock:
        result = _results.get(thread_id)
    if not result:
        return {"status": "not_found", "thread_id": thread_id}
    return result

def clear_results():
    with _lock:
        _results.clear()
    return {"success": True, "message": "Thread results cleared"}
#visual
