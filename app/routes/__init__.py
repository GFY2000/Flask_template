from flask import Blueprint

# 创建蓝图
dify_bp = Blueprint('dify', __name__)
coze_bp = Blueprint('coze', __name__)
general_bp = Blueprint('general', __name__)

# 导入路由模块
from . import coze_routes, dify_routes, general_routes
