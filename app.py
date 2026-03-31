# The main Flask application — connects everything together

import os
import json
import datetime
from platform import processor
from wsgiref.validate import validator

from flask import (Flask, render_template, request,jsonify, session, send_file)
from flask_cors import CORS
from werkzeug.utils import secure_filename

from modules.validation       import InputValidator
from modules.processing       import DataProcessor
from modules.visualization    import ChartGenerator
from modules.serialization    import SessionSerializer
from modules.comparison       import DatasetComparator
from modules.report_generator import ReportGenerator
from modules.threading_tasks  import (run_stats_thread,run_cleaning_thread,run_parallel_tasks,get_thread_result)

app=Flask(__name__)
CORS(app)
app.secret_key  ="smart_data_system_2004"
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024   # 16MB max upload

UPLOAD_FOLDER      = "data/uploads"
ALLOWED_EXTENSIONS = {"csv", "json"}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

validator    = InputValidator()
processor    = DataProcessor()
charts       = ChartGenerator()
serializer   = SessionSerializer()
comparator   = DatasetComparator()
reporter     = ReportGenerator()

def allowed_file(filename: str):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')
@app.route('/api/validate', methods=['POST'])
def validate_inputs():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data received"}), 400

    result = validator.validate_all(
        name     = data.get("name",     ""),
        email    = data.get("email",    ""),
        phone    = data.get("phone",    ""),
        password = data.get("password", "")
    )
    return jsonify(result)
@app.route('/api/validate/field', methods=['POST'])
def validate_field():
    data  = request.get_json()
    field = data.get("field", "")
    value = data.get("value", "")

    if field == "email":
        result = validator.validate_email(value)
    elif field == "phone":
        result = validator.validate_phone(value)
    elif field == "password":
        result = validator.validate_password(value)
    elif field == "name":
        result = validator.validate_name(value)
    else:
        result = {"error": f"Unknown field: {field}"}

    return jsonify(result)
# upload dataset
@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file in request"}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Only CSV and JSON files allowed"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)
# load the file into  processor
    result = processor.load_file(filepath)

    if "error" in result:
        return jsonify(result), 500

    # store filepath in session so other routes can use it
    session['current_file']  = filepath
    session['current_name']  = filename

    return jsonify(result)
#Api for cleaning
@app.route('/api/clean', methods=['POST'])
def clean_data():
    data     = request.get_json()
    strategy = data.get("strategy", "mean")

    # run cleaning in a background thread
    result = run_cleaning_thread(processor, strategy)
    return jsonify(result)

#get stats
@app.route('/api/stats', methods=['GET'])
def get_stats():
    result = processor.compute_statistics()
    return jsonify(result)
#get preview
@app.route('/api/preview', methods=['GET'])
def get_preview():
    result = processor.get_preview(rows=10)
    return jsonify(result)
#filter data
@app.route('/api/filter', methods=['POST'])
def filter_data():
    data = request.get_json()
    column = data.get("column", "")
    value = data.get("value", "")
    operator = data.get("operator", "equals")

    result = processor.filter_data(column, value, operator)
    return jsonify(result)
#for generating charts
@app.route('/api/charts', methods=['GET'])
def get_charts():
    if processor.df is None:
        return jsonify({"error": "No dataset loaded"}), 400

    stats  = processor.compute_statistics()
    result = charts.generate_all(stats, processor.df)
    return jsonify(result)

@app.route('/api/process', methods=['POST'])
def process_all():
    if processor.df is None:
        return jsonify({"error": "No dataset loaded"}), 400


    parallel = run_parallel_tasks(processor)

    # get stats result
    stats  = processor.compute_statistics()

    # generate all charts
    chart_result = charts.generate_all(stats, processor.df)

    # save session to datasets.json
    summary = processor.get_full_summary()
    summary["stats"] = stats
    serializer.save_session(summary)
    return jsonify({
        "success": True,
        "stats": stats,
        "charts": chart_result.get("charts", {}),
        "summary": summary,
        "parallel_log": parallel,
        "processed_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })
#: Thread Result
@app.route('/api/thread/<thread_id>', methods=['GET'])
def thread_result(thread_id):
    result = get_thread_result(thread_id)
    return jsonify(result)

# Compare Two Datasets
@app.route('/api/compare', methods=['POST'])
def compare_datasets():
    if 'file1' not in request.files or 'file2' not in request.files:
        return jsonify({"error": "Need two files for comparison"}), 400

    file1 = request.files['file1']
    file2 = request.files['file2']
    path1 = os.path.join(UPLOAD_FOLDER, secure_filename(file1.filename))
    path2 = os.path.join(UPLOAD_FOLDER, secure_filename(file2.filename))
    file1.save(path1)
    file2.save(path2)
    # load both into temporary processors
    import pandas as pd
    ext1 = os.path.splitext(path1)[-1].lower()
    ext2 = os.path.splitext(path2)[-1].lower()
    df1 = pd.read_csv(path1) if ext1 == ".csv" else pd.read_json(path1)
    df2 = pd.read_csv(path2) if ext2 == ".csv" else pd.read_json(path2)
    comparator.load_datasets(df1, file1.filename, df2, file2.filename)
    result = comparator.full_report()
    return jsonify(result)
#download pdf report
@app.route('/api/report', methods=['GET'])
def download_report():
    if processor.df is None:
        return jsonify({"error": "No dataset loaded"}), 400
    summary = processor.get_full_summary()
    stats   = processor.compute_statistics()
    result  = reporter.get_pdf_base64(summary, stats)
    return jsonify(result)
#HISTORY
@app.route('/api/sessions', methods=['GET'])
def get_sessions():
    result = serializer.load_all_sessions()
    return jsonify(result)
@app.route('/api/sessions/<session_id>', methods=['DELETE'])
def delete_session(session_id):
    result = serializer.delete_session(session_id)
    return jsonify(result)
#storage stats
@app.route('/api/storage', methods=['GET'])
def storage_stats():
    result = serializer.get_storage_stats()
    return jsonify(result)
# finally RUN APP
if __name__ == '__main__':
    app.run(debug=True, port=5000)