import sqlite3
import logging
import os
from flask import Flask, jsonify, redirect, render_template, request, url_for, session
from flask_cors import CORS

# 在导入user蓝图之前设置DeepSeek API Key
# 优先使用环境变量，如果没有则使用默认值
DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY')
if not DEEPSEEK_API_KEY:
    DEEPSEEK_API_KEY = 'sk-5165e17c00054971ad1fa36a9d439d4c'
    os.environ['DEEPSEEK_API_KEY'] = DEEPSEEK_API_KEY

from user import user
from comment import comment
from class_analysis import class_analysis

# 配置日志记录
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

app = Flask(__name__)
app.secret_key = 'learning-analysis-system-secret-key-2024'  # Flask session加密密钥

# 注册蓝图
app.register_blueprint(user)
app.register_blueprint(comment)
app.register_blueprint(class_analysis)

# 配置CORS
CORS(app, resources={
    r"/api/*": {"origins": "*", "methods": ["POST", "OPTIONS"]},
    r"/*": {"origins": "*"}
})

# 用户注册路由
@app.route('/register', methods=['POST'])
def register():
    username = request.form.get('Name')
    password = request.form.get('Password')

    if not username or not password:
        logging.error('用户名或密码为空')
        return "用户名和密码不能为空，请重试。"

    if len(username) < 3 or len(password) < 3:
        return "用户名和密码长度不能少于3个字符。"

    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()

        # 检查用户是否已存在
        c.execute("SELECT * FROM users WHERE username =?", (username,))
        existing_user = c.fetchone()
        if existing_user:
            conn.close()
            return "用户名已存在，请使用其他用户名。"

        # 插入新用户（实际生产环境应使用密码哈希）
        c.execute("INSERT INTO users (username, password) VALUES (?,?)", (username, password))
        conn.commit()
        conn.close()
        logging.info(f'用户 {username} 注册成功')
        # 注册后直接设置session并跳转
        session['username'] = username
        return redirect(url_for('index'))
    except sqlite3.Error as e:
        logging.error(f'数据库操作出错: {e}')
        return "数据库操作出错，请稍后重试。"

# 显示登录页面
@app.route('/login_page')
def login_page():
    return render_template('login.html')

# 根路径重定向到首页
@app.route('/')
def home():
    return redirect(url_for('index'))

@app.route('/analysis.html')
def analysis():
    return render_template('analysis.html')

@app.route('/api/teach.html')
def teach():
    return render_template('teach.html')

@app.route('/about.html')
def about():
    return render_template('about.html')

@app.route('/habits.html')
def habit():
    return render_template('habits.html')

@app.route('/contact.html')
def contact():
    return render_template('contact.html')

@app.route('/post_comment.html')
def post_comment():
    return render_template('post_comment.html')

@app.route('/login', methods=['POST'])
def handle_login():
    username = request.form.get('Name')
    password = request.form.get('Password')

    if not username or not password:
        logging.error('用户名或密码为空')
        return "用户名和密码不能为空，请重试。"

    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()

        c.execute("SELECT * FROM users WHERE username =? AND password =?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            logging.info(f'用户 {username} 登录成功')
            session['username'] = username  # 保存登录状态到session
            return redirect(url_for('index'))
        else:
            logging.warning(f'用户 {username} 登录失败，用户名或密码错误')
            return "用户名或密码错误，请重试。"
    except sqlite3.Error as e:
        logging.error(f'数据库操作出错: {e}')
        return "数据库操作出错，请稍后重试。"

# 退出登录
@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login_page'))

@app.route('/index.html')
def index():
    return render_template('index.html')


if __name__ == '__main__':
    app.run(debug=True)

