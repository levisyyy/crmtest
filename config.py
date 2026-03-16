import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'crm-secret-key-2026'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///crm.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    PERMANENT_SESSION_LIFETIME = 28800  # 8小时
