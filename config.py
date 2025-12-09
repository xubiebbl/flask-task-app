import os
from dotenv import load_dotenv
from pathlib import Path

# 加载.env文件中的环境变量
BASE_DIR = Path(__file__).parent
load_dotenv()


class Config:
    # 安全密钥，用于加密会话等
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

    # 使用环境变量中的数据库URL，如果没有则用SQLite
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///database/app.db"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # 会话配置
    SESSION_COOKIE_SECURE = False  # 开发时为False，生产应为True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    # 在生产环境中应该使用环境变量设置SECRET_KEY


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
