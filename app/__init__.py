from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
import os
from config.config import config
from utils.logger import Logger

# 初始化扩展
db = SQLAlchemy()
migrate = Migrate()

# 初始化日志系统
logger = Logger(app_name='insurance_info_extraction')

def create_app(config_name='default'):
    """应用工厂函数"""
    app = Flask(__name__)
    
    # 加载配置
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    # 初始化扩展
    db.init_app(app)
    migrate.init_app(app, db)
    
    # 初始化CORS支持跨域请求
    CORS(app, 
         origins=['*'],  # 允许所有源
         methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],  # 允许的HTTP方法
         allow_headers=['Content-Type', 'Authorization']  # 允许的请求头
    )
    
    # 注册蓝图
    from app.routes import dify_bp, coze_bp, general_bp
    app.register_blueprint(dify_bp, url_prefix='/dify')
    app.register_blueprint(coze_bp, url_prefix='/coze')
    app.register_blueprint(general_bp, url_prefix='/general')
    
    # 导入所有模型，确保SQLAlchemy能够发现它们
    from app.models import InsuranceCompanyInfo, InsuranceInformationFileUpload
    
    # 创建数据库表
    with app.app_context():
        db.create_all()
    
    return app
