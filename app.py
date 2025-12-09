from flask import Flask, render_template, redirect, url_for, flash, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    logout_user,
    login_required,
    current_user,
)
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, EqualTo, ValidationError
from datetime import datetime
import os
from config import config

# 初始化扩展
db = SQLAlchemy()
login_manager = LoginManager()


def create_app(config_name="default"):
    """应用工厂函数"""
    app = Flask(__name__)

    # 加载配置
    app.config.from_object(config[config_name])

    # 初始化扩展
    db.init_app(app)
    login_manager.init_app(app)

    # 设置登录视图和消息
    login_manager.login_view = "auth.login"
    login_manager.login_message = "请先登录以访问此页面"
    login_manager.login_message_category = "warning"

    # 注册蓝图（如果有的话）
    # app.register_blueprint(auth_bp, url_prefix='/auth')

    return app


# 创建应用实例
app = create_app()


# 用户模型
class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关系
    tasks = db.relationship(
        "Task", backref="author", lazy=True, cascade="all, delete-orphan"
    )


# 任务模型
class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    is_completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # 外键
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)


# 表单类
class RegistrationForm(FlaskForm):
    username = StringField(
        "用户名",
        validators=[
            DataRequired(message="用户名不能为空"),
            Length(min=3, max=80, message="用户名长度必须在3-80个字符之间"),
        ],
    )
    email = StringField(
        "邮箱", validators=[DataRequired(message="邮箱不能为空"), Length(max=120)]
    )
    password = PasswordField(
        "密码",
        validators=[
            DataRequired(message="密码不能为空"),
            Length(min=6, message="密码长度至少6位"),
        ],
    )
    confirm_password = PasswordField(
        "确认密码",
        validators=[
            DataRequired(message="请确认密码"),
            EqualTo("password", message="两次输入的密码不一致"),
        ],
    )
    submit = SubmitField("注册")

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError("该用户名已被使用")

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError("该邮箱已被注册")


class LoginForm(FlaskForm):
    username = StringField("用户名", validators=[DataRequired()])
    password = PasswordField("密码", validators=[DataRequired()])
    submit = SubmitField("登录")


class TaskForm(FlaskForm):
    title = StringField(
        "任务标题",
        validators=[
            DataRequired(message="标题不能为空"),
            Length(max=100, message="标题不能超过100个字符"),
        ],
    )
    description = TextAreaField("任务描述", validators=[Length(max=500)])
    submit = SubmitField("保存任务")


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# 路由和视图函数
@app.route("/")
def index():
    """首页"""
    if current_user.is_authenticated:
        # 登录用户显示任务列表
        tasks = (
            Task.query.filter_by(user_id=current_user.id)
            .order_by(Task.created_at.desc())
            .all()
        )
        return render_template("index.html", tasks=tasks)
    else:
        # 未登录用户显示欢迎页面
        return render_template("index.html", tasks=None)


@app.route("/register", methods=["GET", "POST"])
def register():
    """用户注册"""
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    form = RegistrationForm()
    if form.validate_on_submit():
        # 创建用户（实际项目中应该使用密码哈希，这里为了简化）
        user = User(
            username=form.username.data,
            email=form.email.data,
            password_hash=form.password.data,  # 实际中应该使用hash
        )
        db.session.add(user)
        db.session.commit()

        flash("注册成功！请登录。", "success")
        return redirect(url_for("login"))

    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    """用户登录"""
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()

        # 验证用户（实际中应该验证密码哈希）
        if user and user.password_hash == form.password.data:
            login_user(user)
            flash("登录成功！", "success")
            next_page = request.args.get("next")
            return redirect(next_page) if next_page else redirect(url_for("index"))
        else:
            flash("用户名或密码错误", "danger")

    return render_template("login.html", form=form)


@app.route("/logout")
@login_required
def logout():
    """用户登出"""
    logout_user()
    flash("您已成功登出", "info")
    return redirect(url_for("index"))


@app.route("/task/new", methods=["GET", "POST"])
@login_required
def new_task():
    """创建新任务"""
    form = TaskForm()

    if form.validate_on_submit():
        task = Task(
            title=form.title.data,
            description=form.description.data,
            user_id=current_user.id,
        )
        db.session.add(task)
        db.session.commit()

        flash("任务创建成功！", "success")
        return redirect(url_for("index"))

    return render_template("task_form.html", form=form, title="创建任务")


@app.route("/task/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit_task(task_id):
    """编辑任务"""
    task = Task.query.get_or_404(task_id)

    # 检查权限
    if task.user_id != current_user.id:
        flash("无权访问此任务", "danger")
        return redirect(url_for("index"))

    form = TaskForm()

    if form.validate_on_submit():
        task.title = form.title.data
        task.description = form.description.data
        db.session.commit()

        flash("任务更新成功！", "success")
        return redirect(url_for("index"))
    elif request.method == "GET":
        form.title.data = task.title
        form.description.data = task.description

    return render_template("task_form.html", form=form, title="编辑任务")


@app.route("/task/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    """删除任务"""
    task = Task.query.get_or_404(task_id)

    if task.user_id != current_user.id:
        flash("无权操作此任务", "danger")
        return redirect(url_for("index"))

    db.session.delete(task)
    db.session.commit()

    flash("任务已删除", "info")
    return redirect(url_for("index"))


@app.route("/task/<int:task_id>/toggle", methods=["POST"])
@login_required
def toggle_task(task_id):
    """切换任务完成状态"""
    task = Task.query.get_or_404(task_id)

    if task.user_id != current_user.id:
        flash("无权操作此任务", "danger")
        return redirect(url_for("index"))

    task.is_completed = not task.is_completed
    db.session.commit()

    return redirect(url_for("index"))


# 错误处理
@app.errorhandler(404)
def not_found_error(error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template("500.html"), 500


if __name__ == "__main__":
    # 创建数据库表（如果不存在）
    with app.app_context():
        db.create_all()
        print("✅ 数据库表创建成功！")

    # 获取环境变量中的端口（云平台会自动设置）
    port = int(os.environ.get("PORT", 5000))

    # 运行应用（生产环境关闭debug）
    app.run(host="0.0.0.0", port=port, debug=False)
