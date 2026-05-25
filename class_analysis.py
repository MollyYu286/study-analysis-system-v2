from flask import Blueprint, request, jsonify
from flask_cors import CORS
import pandas as pd

class_analysis = Blueprint('class_analysis', __name__)
CORS(class_analysis)

@class_analysis.route('/api/teach.html', methods=['POST', 'OPTIONS'])
def analyze_scores():
    if request.method == 'OPTIONS':
        # 处理预检请求
        response = jsonify({'status': 'ok'})
        return response
    try:
        # 处理 POST 请求
        if 'excelFile' not in request.files:
            return jsonify({'status': 'error', 'error': 'No file uploaded'}), 400
        file = request.files['excelFile']
        if file.filename == '':
            return jsonify({'status': 'error', 'error': 'No selected file'}), 400

        # 读取 Excel 文件
        df = pd.read_excel(file)

        # 获取用户选择的科目
        subject = request.form.get('subject')
        if not subject:
            return jsonify({'status': 'error', 'error': 'No subject selected'}), 400

        # 检查所选科目是否存在于 DataFrame 中
        if subject not in df.columns:
            return jsonify({'status': 'error', 'error': f'Subject {subject} not found in the file'}), 400

        # 获取所选科目的成绩
        scores = df[subject].tolist()
        # 确保所有成绩都是数值类型
        scores = [float(score) for score in scores if pd.notna(score)]

        # 计算统计数据
        avg = sum(scores) / len(scores)
        max_score = max(scores)
        min_score = min(scores)
        excellent_count = len([score for score in scores if score >= 85])
        pass_count = len([score for score in scores if score >= 60])
        fail_count = len(scores) - pass_count
        excellent_rate = (excellent_count / len(scores)) * 100
        pass_rate = (pass_count / len(scores)) * 100
        fail_rate = (fail_count / len(scores)) * 100

        analysis = {
            'avg': round(avg, 1),
            'max': max_score,
            'min': min_score,
            'excellent_count': excellent_count,
            'excellent_rate': round(excellent_rate, 1),
            'pass_count': pass_count,
            'pass_rate': round(pass_rate, 1),
            'fail_count': fail_count,
            'fail_rate': round(fail_rate, 1)
        }

        return jsonify({'status': 'success', 'data': df.to_dict(orient='records'), 'headers': df.columns.tolist(), 'analysis': {subject: analysis}})
    except Exception as e:
        return jsonify({'status': 'error', 'error': str(e)}), 500