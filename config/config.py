import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """基础配置类"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or '695ad5462c7f93db53eeafc2453c675ac56f82a15711ed18597d3c50c424a69e'
    
    # 数据库配置
    DB_HOST = os.environ.get('DB_HOST') or '10.0.10.63'
    DB_PORT = os.environ.get('DB_PORT') or '3306'
    DB_NAME = os.environ.get('DB_NAME') or 'Insurance_info_extraction'
    DB_USER = os.environ.get('DB_USER') or 'codergfy'
    DB_PASSWORD = os.environ.get('DB_PASSWORD') or 'Gfy0207+'
    
    # 构建数据库连接字符串
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        "?charset=utf8mb4"
    )
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
    }
    
    # 文件上传配置
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or 'upload'
    
    # 文件输出配置
    OUTPUT_FOLDER = os.environ.get('OUTPUT_FOLDER') or 'output'
    
    # URL前缀
    # URL_PREFIX = os.environ.get('URL_PREFIX') or 'http://10.0.10.63:5000'
    URL_PREFIX = os.environ.get('URL_PREFIX') or 'http://10.1.112.166:5000'
    DIFY_URL_PREFIX = os.environ.get('DIFY_URL_PREFIX') or 'http://10.0.10.61/v1'

    # 安全地解析MAX_CONTENT_LENGTH
    try:
        max_content_length = os.environ.get('MAX_CONTENT_LENGTH', '16777216')
        # 移除可能的注释和空白字符
        max_content_length = max_content_length.split('#')[0].strip()
        MAX_CONTENT_LENGTH = int(max_content_length)
    except (ValueError, AttributeError):
        MAX_CONTENT_LENGTH = 16777216  # 默认16MB
    
    # 确保上传目录存在
    @staticmethod
    def init_app(app):
        upload_dir = os.path.join(os.getcwd(), Config.UPLOAD_FOLDER)
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)
            
    # Coze保险信息提取token
    COZE_TOKEN = os.environ.get('COZE_TOKEN') or 'pat_DNCMHgQnbrp4Sd821gx6jS3tcceOT4b3PD3S4TJRIcy3PBQA4boH1Lrhj682CQxC'
    
    # dify平台token
    DIFY_TOKEN = os.environ.get('DIFY_TOKEN') or 'app-kA2obaiYaernwdY7LnFdTpmn'

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True

class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False

class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

# 配置字典
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
