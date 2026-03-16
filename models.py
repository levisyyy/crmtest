from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timezone, timedelta

db = SQLAlchemy()

# 北京时区
BEIJING_TZ = timezone(timedelta(hours=8))

def now_beijing():
    return datetime.now(BEIJING_TZ)


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Opportunity(db.Model):
    __tablename__ = 'opportunities'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    customer_name = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=True)
    stage = db.Column(db.String(50), nullable=False)
    owner = db.Column(db.String(50), nullable=False)
    is_public = db.Column(db.Boolean, default=False)  # 是否在公海
    public_time = db.Column(db.DateTime, nullable=True)  # 掉落公海时间
    expected_close_date = db.Column(db.Date, nullable=True)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=now_beijing)
    updated_at = db.Column(db.DateTime, default=now_beijing, onupdate=now_beijing)

    follow_ups = db.relationship('FollowUp', backref='opportunity', cascade='all, delete-orphan')

    STAGES = [
        '初步接触',
        '需求确认',
        '方案报价',
        '谈判中',
        '已赢单',
        '已输单'
    ]


class FollowUp(db.Model):
    __tablename__ = 'follow_ups'

    id = db.Column(db.Integer, primary_key=True)
    opportunity_id = db.Column(db.Integer, db.ForeignKey('opportunities.id'), nullable=False)
    follow_up_time = db.Column(db.DateTime, nullable=False, default=now_beijing)
    method = db.Column(db.String(50), nullable=False)
    content = db.Column(db.Text, nullable=False)
    operator = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=now_beijing)

    METHODS = [
        '电话',
        '邮件',
        '拜访',
        '微信',
        '其他'
    ]
