from flask import Blueprint, render_template, request, redirect, url_for
import sqlite3

# 创建 Blueprint 实例
comment = Blueprint('comment', __name__)

# 数据库表创建函数
def create_tables():
    try:
        # 连接到 SQLite 数据库
        conn = sqlite3.connect('demo.db')
        c = conn.cursor()

        # 创建帖子表
        c.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL
            )
        ''')

        # 创建评论表
        c.execute('''
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                FOREIGN KEY (post_id) REFERENCES posts(id)
            )
        ''')

        # 提交更改并关闭连接
        conn.commit()
        conn.close()
    except sqlite3.Error as e:
        print(f"数据库表创建出错: {e}")

# 调用表创建函数
create_tables()

@comment.route('/post_comment.html')
def index():
    try:
        # 连接到数据库
        conn = sqlite3.connect('demo.db')
        c = conn.cursor()

        # 查询所有帖子
        c.execute('SELECT * FROM posts')
        posts = c.fetchall()

        # 为每个帖子查询对应的评论
        for i, post in enumerate(posts):
            post_id = post[0]
            c.execute('SELECT * FROM comments WHERE post_id =?', (post_id,))
            comments = c.fetchall()
            posts[i] = post + (comments,)

        # 关闭数据库连接
        conn.close()

        return render_template('post_comment.html', posts=posts)
    except sqlite3.Error as e:
        print(f"查询帖子和评论出错: {e}")
        return "查询出错，请稍后重试。"

@comment.route('/add_post', methods=['POST'])
def add_post():
    try:
        title = request.form.get('post_title')
        content = request.form.get('post_content')

        # 连接到数据库
        conn = sqlite3.connect('demo.db')
        c = conn.cursor()

        # 插入新帖子
        c.execute('INSERT INTO posts (title, content) VALUES (?,?)', (title, content))

        # 提交更改并关闭连接
        conn.commit()
        conn.close()

        return redirect(url_for('comment.index'))
    except sqlite3.Error as e:
        print(f"添加帖子出错: {e}")
        return "添加帖子出错，请稍后重试。"

@comment.route('/add_comment/<int:post_id>', methods=['POST'])
def add_comment(post_id):
    try:
        content = request.form.get('comment_content')

        # 连接到数据库
        conn = sqlite3.connect('demo.db')
        c = conn.cursor()

        # 插入新评论
        c.execute('INSERT INTO comments (post_id, content) VALUES (?,?)', (post_id, content))

        # 提交更改并关闭连接
        conn.commit()
        conn.close()

        return redirect(url_for('comment.index'))
    except sqlite3.Error as e:
        print(f"添加评论出错: {e}")
        return "添加评论出错，请稍后重试。"