import os
from flask import Blueprint, jsonify, request
import logging
from openai import OpenAI

# 配置日志
logging.basicConfig(level=logging.DEBUG)

# 创建Blueprint实例
user = Blueprint('user', __name__)

# DeepSeek API 配置 - 只从环境变量读取！不要把密钥写死在代码里
DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY')

if DEEPSEEK_API_KEY:
    try:
        client = OpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url="https://api.deepseek.com"
        )
        logging.info("DeepSeek API 客户端初始化成功")
    except Exception as e:
        client = None
        logging.error(f"DeepSeek API 客户端初始化失败: {e}")
else:
    client = None
    logging.warning("DEEPSEEK_API_KEY 环境变量未设置，AI功能将使用本地分析")

# 存储分析数据
analysis_data = {
    'weakSubjects': [],
    'studyTime': 0,
    'scores': {},
    'studyHours': {}
}

def get_deepseek_recommendations(analysis_data):
    """使用DeepSeek API生成智能学习建议"""
    if not client:
        logging.warning("DeepSeek客户端不可用，使用本地分析")
        return generate_local_recommendations(analysis_data)

    scores = analysis_data.get('scores', {})
    study_hours = analysis_data.get('studyHours', {})
    avg_score = sum(scores.values()) / len(scores) if scores else 0
    weak_subjects = [subj for subj, score in scores.items() if score < 60]

    prompt = f"""根据以下学习数据给出简洁的分析建议：
成绩：{scores}
平均分：{avg_score:.1f}
薄弱科目：{weak_subjects}
学习时长：{study_hours}

请用Markdown格式输出（标题用##，要点用-），简洁明了，不要长篇大论。"""

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是专业学习分析师。请用Markdown格式（##标题、-列表）给出个性化分析建议，语气亲切鼓励，突出数据洞察和可执行建议。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=800,
            stream=False,
            timeout=15
        )
        result = response.choices[0].message.content
        logging.info("DeepSeek API 调用成功")
        return result
    except Exception as e:
        logging.error(f"DeepSeek API调用失败: {str(e)}")
        return generate_local_recommendations(analysis_data)

def generate_local_recommendations(analysis_data):
    """当API不可用时，生成本地建议"""
    scores = analysis_data.get('scores', {})
    study_hours = analysis_data.get('studyHours', {})

    if not scores:
        return "请先录入学习数据，系统将为您生成个性化建议。"

    avg_score = sum(scores.values()) / len(scores) if scores else 0
    weak_subjects = [subj for subj, score in scores.items() if score < 60]

    report = "## 总体情况\n\n"
    report += f"平均分：{avg_score:.1f} 分\n\n"

    if weak_subjects:
        report += "## 薄弱科目\n\n"
        for subj in weak_subjects:
            report += f"- {subj}：{scores[subj]} 分\n"
        report += "\n## 改进建议\n\n"
        report += "- 针对薄弱科目制定专项学习计划\n"
        report += "- 每天额外安排30分钟进行针对性练习\n"
        report += "- 整理错题本，定期复习\n\n"
    else:
        report += "各科成绩均达到及格线，继续保持！\n\n"

    if study_hours:
        total_hours = sum(study_hours.values())
        report += f"## 学习时间\n\n"
        report += f"总学习时长：{total_hours:.1f} 小时\n"
        if total_hours < 10:
            report += "建议适当增加学习时间。\n"
        elif total_hours > 30:
            report += "学习时间充足，注意劳逸结合。\n"
        else:
            report += "学习时间安排合理。\n"

    report += "\n## 短期计划（1周）\n\n"
    report += "- 每天复习当天所学内容\n"
    report += "- 完成所有作业并自我检查\n"
    report += "- 周末进行一次小测验\n\n"

    report += "## 长期计划（1个月）\n\n"
    report += "- 建立知识框架，系统梳理各科知识点\n"
    report += "- 每周进行一次综合练习\n"
    report += "- 定期回顾和调整学习策略\n"

    return report

@user.route('/submit-study-data', methods=['POST'])
def handle_study_data():
    data = request.get_json()
    if not data:
        return jsonify({'error': '请求体为空'}), 400

    required_fields = ['subject', 'score', 'study_hours']
    if not all(field in data for field in required_fields):
        return jsonify({'error': '缺少必要字段'}), 400

    subject = data['subject']
    score = float(data['score'])
    study_hours = float(data['study_hours'])

    if score < 0 or score > 100:
        return jsonify({'error': '成绩应在0-100之间'}), 400
    if study_hours <= 0:
        return jsonify({'error': '学习时长应大于0'}), 400

    # 更新数据集
    analysis_data['scores'][subject] = score
    analysis_data['studyHours'][subject] = study_hours

    avg_score = sum(analysis_data['scores'].values()) / len(analysis_data['scores']) if analysis_data['scores'] else 0
    total_hours = sum(analysis_data['studyHours'].values())
    weak_subjects = [subj for subj, score in analysis_data['scores'].items() if score < 60]

    # 获取AI建议
    logging.info(f"正在获取分析建议，client状态: {'可用' if client else '不可用'}")
    ai_recommendations = get_deepseek_recommendations(analysis_data)

    response_data = {
        'status': 'success',
        'analysis': {
            'avgScore': round(avg_score, 1),
            'totalHours': total_hours,
            'weakSubjects': weak_subjects,
            'aiRecommendations': ai_recommendations,
            'subjects': {
                'labels': list(analysis_data['scores'].keys()),
                'scores': list(analysis_data['scores'].values()),
                'hours': list(analysis_data['studyHours'].values())
            }
        }
    }
    return jsonify(response_data)
