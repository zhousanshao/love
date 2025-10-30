from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date
import os
from PIL import Image
import random

# 获取项目绝对路径
current_file_path = os.path.abspath(__file__)
PROJECT_ROOT = os.path.dirname(current_file_path)
print(f"项目根目录：{PROJECT_ROOT}")

app = Flask(__name__)
app.config['SECRET_KEY'] = 'a8f5d5g9j2k7l3m0n1p4q6r8s2t0u5v7w3x9y1z'
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(PROJECT_ROOT, 'love_space.db')}"
app.config['UPLOAD_FOLDER'] = os.path.join(PROJECT_ROOT, 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB上传限制
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 初始化数据库
db = SQLAlchemy(app)

# 自动创建uploads文件夹
try:
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    print(f"✅ uploads 文件夹就绪：{app.config['UPLOAD_FOLDER']}")
except Exception as e:
    print(f"❌ 创建uploads文件夹失败：{str(e)}")

# 数据库模型
class Photo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    date = db.Column(db.Date, nullable=False)
    location = db.Column(db.String(100))
    url = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Anniversary(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    date = db.Column(db.Date, nullable=False)

# 新增：爱情清单模型
class Wish(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    is_done = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# 新增：情侣问答模型
class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.String(300), nullable=False)
    my_answer = db.Column(db.Text)
    partner_answer = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# 情侣问题库
LOVE_QUESTIONS = [
    "第一次约会印象最深的事是什么？",
    "对方做过最让你感动的事？",
    "你眼中对方最大的优点是？",
    "想和对方一起去哪个地方旅行？",
    "第一次见面对方穿什么衣服？",
    "对方的哪个瞬间让你觉得很可爱？",
    "今年想和对方完成的一件事？",
    "如果用一个词形容对方，你会选什么？",
    "和对方吵架后，通常谁先道歉？",
    "对方最喜欢的一首歌是什么？"
]

# 初始化数据库
with app.app_context():
    db.create_all()
    if not Anniversary.query.filter_by(name='恋爱开始').first():
        first_day = Anniversary(name='恋爱开始', date=date(2025, 10, 11))
        db.session.add(first_day)
        db.session.commit()

# 首页
@app.route('/')
def index():
    # 恋爱天数计算
    love_start = Anniversary.query.filter_by(name='恋爱开始').first()
    love_start_date = love_start.date if love_start else date(2025, 10, 11)
    today = date.today()
    love_days = (today - love_start_date).days
    
    # 纪念日计算
    next_anniversary = date(today.year + 1, love_start_date.month, love_start_date.day)
    if next_anniversary < today:
        next_anniversary = date(today.year + 2, love_start_date.month, love_start_date.day)
    anniversary_days = (next_anniversary - today).days
    
    # 所有数据
    photos = Photo.query.order_by(Photo.date.desc()).all()
    messages = Message.query.order_by(Message.created_at.desc()).all()
    wishes = Wish.query.order_by(Wish.is_done, Wish.created_at.desc()).all()
    questions = Question.query.order_by(Question.created_at.desc()).all()
    
    return render_template('index.html',
                          love_days=love_days,
                          anniversary_days=anniversary_days,
                          photos=photos,
                          messages=messages,
                          wishes=wishes,
                          questions=questions)

# 上传照片
@app.route('/upload-photo', methods=['POST'])
def upload_photo():
    if 'photo' not in request.files:
        return jsonify({'status': 'error', 'msg': '请选择照片'})
    
    file = request.files['photo']
    if file.filename == '':
        return jsonify({'status': 'error', 'msg': '未选择文件'})
    
    try:
        title = request.form.get('title', '未命名')
        date_str = request.form.get('date')
        location = request.form.get('location', '未知地点')
        
        if not date_str:
            return jsonify({'status': 'error', 'msg': '请选择日期'})
        
        photo_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        file_prefix = os.path.splitext(file.filename)[0][:10].replace(' ', '_')
        filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file_prefix}.{os.path.splitext(file.filename)[1][1:]}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        print(f"📤 准备保存照片：{filename} -> {filepath}")
        
        try:
            with Image.open(file) as img:
                img.thumbnail((800, 600))
                img.save(filepath)
            print(f"✅ 照片保存成功")
        except Exception as save_err:
            print(f"❌ 照片保存失败：{str(save_err)}")
            return jsonify({'status': 'error', 'msg': f'保存失败：{str(save_err)}'})
        
        new_photo = Photo(
            title=title,
            date=photo_date,
            location=location,
            url=f'uploads/{filename}'
        )
        db.session.add(new_photo)
        db.session.commit()
        
        return jsonify({'status': 'success'})
    except Exception as e:
        print(f"❌ 上传错误：{str(e)}")
        return jsonify({'status': 'error', 'msg': str(e)})

# 发送悄悄话
@app.route('/send-message', methods=['POST'])
def send_message():
    content = request.form.get('content', '').strip()
    if not content:
        return jsonify({'status': 'error', 'msg': '内容不能为空'})
    
    try:
        new_msg = Message(content=content)
        db.session.add(new_msg)
        db.session.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        print(f"❌ 发送错误：{str(e)}")
        return jsonify({'status': 'error', 'msg': str(e)})

# 删除照片
@app.route('/delete-photo/<int:photo_id>', methods=['POST'])
def delete_photo(photo_id):
    try:
        photo = Photo.query.get(photo_id)
        if not photo:
            return jsonify({'status': 'error', 'msg': '照片不存在'})
        
        photo_file_path = os.path.join(app.config['UPLOAD_FOLDER'], os.path.basename(photo.url))
        if os.path.exists(photo_file_path):
            os.remove(photo_file_path)
            print(f"🗑️ 删除本地照片：{photo_file_path}")
        
        db.session.delete(photo)
        db.session.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        db.session.rollback()
        print(f"❌ 删除照片错误：{str(e)}")
        return jsonify({'status': 'error', 'msg': str(e)})

# 删除悄悄话
@app.route('/delete-message/<int:msg_id>', methods=['POST'])
def delete_message(msg_id):
    try:
        message = Message.query.get(msg_id)
        if not message:
            return jsonify({'status': 'error', 'msg': '悄悄话不存在'})
        
        db.session.delete(message)
        db.session.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        db.session.rollback()
        print(f"❌ 删除悄悄话错误：{str(e)}")
        return jsonify({'status': 'error', 'msg': str(e)})

# 爱情清单接口
@app.route('/add-wish', methods=['POST'])
def add_wish():
    content = request.form.get('content', '').strip()
    if not content:
        return jsonify({'status': 'error', 'msg': '清单内容不能为空'})
    
    try:
        new_wish = Wish(content=content)
        db.session.add(new_wish)
        db.session.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'msg': str(e)})

@app.route('/toggle-wish/<int:wish_id>', methods=['POST'])
def toggle_wish(wish_id):
    try:
        wish = Wish.query.get(wish_id)
        if not wish:
            return jsonify({'status': 'error', 'msg': '清单不存在'})
        wish.is_done = not wish.is_done
        db.session.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'msg': str(e)})

@app.route('/delete-wish/<int:wish_id>', methods=['POST'])
def delete_wish(wish_id):
    try:
        wish = Wish.query.get(wish_id)
        if not wish:
            return jsonify({'status': 'error', 'msg': '清单不存在'})
        db.session.delete(wish)
        db.session.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'msg': str(e)})

# 情侣问答接口
@app.route('/get-random-question', methods=['GET'])
def get_random_question():
    existing_questions = [q.question for q in Question.query.all()]
    available_questions = [q for q in LOVE_QUESTIONS if q not in existing_questions]
    random_question = random.choice(available_questions) if available_questions else random.choice(LOVE_QUESTIONS)
    return jsonify({'status': 'success', 'question': random_question})

@app.route('/save-answer', methods=['POST'])
def save_answer():
    question = request.form.get('question', '').strip()
    answer_type = request.form.get('type', '')
    answer = request.form.get('answer', '').strip()
    
    if not question or not answer_type or not answer:
        return jsonify({'status': 'error', 'msg': '参数不完整'})
    
    try:
        q = Question.query.filter_by(question=question).first()
        if not q:
            q = Question(question=question)
            db.session.add(q)
        if answer_type == 'my':
            q.my_answer = answer
        else:
            q.partner_answer = answer
        db.session.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'msg': str(e)})

@app.route('/delete-question/<int:q_id>', methods=['POST'])
def delete_question(q_id):
    try:
        q = Question.query.get(q_id)
        if not q:
            return jsonify({'status': 'error', 'msg': '问答记录不存在'})
        db.session.delete(q)
        db.session.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'msg': str(e)})

if __name__ == '__main__':
    app.run(debug=True)