#!/usr/bin/env python3
"""
主启动文件
支持使用Flask开发服务器或Gunicorn WSGI服务器
"""

import os
import sys
from app import create_app
from utils.logger import info, error

# 获取配置环境
config_name = os.environ.get('FLASK_ENV', 'development')
info(f"当前运行环境: {config_name}")

# 创建应用实例
app = create_app(config_name)
info(f"应用已创建，准备启动服务...")

if __name__ == '__main__':
    # 判断是否使用Gunicorn模式
    use_gunicorn = '--gunicorn' in sys.argv
    
    if use_gunicorn:
        # 使用Gunicorn启动（生产环境）- 此部分不会执行，由gunicorn调用
        info("使用Gunicorn启动服务，提供并行访问支持")
        # Gunicorn会直接导入app变量，无需额外代码
    else:
        # 使用Flask开发服务器启动（开发环境）
        host = '0.0.0.0'
        port = int(os.environ.get('PORT', 5000))
        debug = app.config.get('DEBUG', True)
        
        info(f"使用Flask开发服务器启动: host={host}, port={port}, debug={debug}")
        try:
            app.run(
                host=host,
                port=port,
                debug=debug
            )
        except Exception as e:
            error(f"服务器启动失败: {str(e)}", exc_info=True)
