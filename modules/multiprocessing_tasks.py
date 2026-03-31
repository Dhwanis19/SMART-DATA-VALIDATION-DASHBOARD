# Multiprocessing uses multiple CPU cores at the same time
# using it here to generate multiple charts simultaneously
# Each chart goes to a different CPU core — much faster!

import multiprocessing
import datetime
from utils.decorators import log_decorator, error_handler
# Worker function
def _chart_worker(args):
    chart_type, values, col_name = args
    try:
        # import
        from modules.visualization import ChartGenerator
        gen = ChartGenerator()

        if chart_type == "histogram":
            return chart_type, gen.histogram(values, col_name)
        elif chart_type == "line":
            return chart_type, gen.line_chart(values, col_name)
        elif chart_type == "bar":
            return chart_type, gen.bar_chart({col_name: {"mean": sum(values)/len(values)}})
        else:
            return chart_type, {"error": f"Unknown chart type: {chart_type}"}

    except Exception as e:
        return chart_type, {"error": str(e)}


# Multiprocessing

@log_decorator
@error_handler
def generate_charts_parallel(df):
    numeric_cols = df.select_dtypes(include='number').columns.tolist()

    if not numeric_cols:
        return {"error": "No numeric columns found"}

    # build task list
    tasks = []
    col   = numeric_cols[0]
    values = df[col].dropna().tolist()

    tasks.append(("histogram", values, col))
    tasks.append(("line",      values, col))

    if len(numeric_cols) >= 2:
        tasks.append(("bar", values, col))

    try:
        cpu_count = min(multiprocessing.cpu_count(), len(tasks))
        with multiprocessing.Pool(processes=cpu_count) as pool:
            results = pool.map(_chart_worker, tasks)

        charts = {}
        for chart_type, result in results:
            charts[chart_type] = result

        return {
            "success"    : True,
            "charts"     : charts,
            "cpu_cores"  : cpu_count,
            "tasks_run"  : len(tasks),
            "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    except Exception as e:
        # fallback — run without multiprocessing if pool fails
        from modules.visualization import ChartGenerator
        gen    = ChartGenerator()
        charts = {}

        for task in tasks:
            chart_type, result = _chart_worker(task)
            charts[chart_type]  = result

        return {
            "success"  : True,
            "charts"   : charts,
            "note"     : "Ran without multiprocessing — fallback mode",
            "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }