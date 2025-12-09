"""
数据库初始化脚本
在首次运行应用前，可以运行此脚本创建数据库表结构
"""

import os
import sys

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app, db


def init_database():
    """初始化数据库"""
    with app.app_context():
        # 创建所有表
        db.create_all()
        print("✅ 数据库表创建成功！")

        # 可选的：添加初始数据
        # from app import User
        # if not User.query.first():
        #     admin = User(username='admin', email='admin@example.com', password_hash='admin123')
        #     db.session.add(admin)
        #     db.session.commit()
        #     print("✅ 初始用户创建成功！")


if __name__ == "__main__":
    init_database()
