import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, request, jsonify, render_template

from modules.validation import validate_all
from modules.processing import DataProcessor
from modules.serialization import save_result
from modules.threading_tasks import run_threaded_analysis
from modules.multiprocessing_tasks import run_multiprocess_analysis

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5 MB max upload

# Built-in sample CSV if no file is uploaded
SAMPLE_CSV = """age,salary,score,years_exp
23,35000,72,1
28,52000,85,4
34,67000,91,9
45,85000,88,18
31,61000,79,7
27,48000,66,3
39,73000,94,14
52,92000,87,25
29,55000,78,5
36,70000,90,11
24,38000,69,2
41,80000,82,16
"""

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/process', methods=['POST'])
def process():
    # 1. Validate inputs
    name     = request.form.get('name', '')
    email    = request.form.get('email', '')
    phone    = request.form.get('phone', '')
    password = request.form.get('password', '')

    errors = validate_all(name, email, phone, password)
    if errors:
        return jsonify({"errors": errors}), 400

    # 2. Load dataset
    file = request.files.get('dataset')
    if file and file.filename:
        raw   = file.read().decode('utf-8')
        ftype = 'json' if file.filename.endswith('.json') else 'csv'
    else:
        raw, ftype = SAMPLE_CSV, 'csv'

    # 3. Process with DataProcessor (multiple inheritance, abstract class, mixins)
    try:
        processor = DataProcessor(raw, ftype)
        stats     = processor.process()
        chart_data = processor.get_chart_data()
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    # 4. Concurrent processing (threading + multiprocessing)
    thread_results = run_threaded_analysis(stats)
    proc_results   = run_multiprocess_analysis(stats)

    # 5. Serialize and save
    user_info = {"name": name, "email": email, "phone": phone}
    save_result(user_info, stats)

    return jsonify({
        "stats":          stats,
        "chart_data":     chart_data,
        "thread_results": thread_results,
        "proc_results":   proc_results,
        "rows":           len(processor),
        "columns":        processor.summary()["columns"],
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)
