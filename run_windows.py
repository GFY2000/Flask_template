#!/usr/bin/env python3
"""
主启动文件 - Windows环境下使用Waitress作为生产级WSGI服务器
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
    # 判断是否使用生产模式
    use_production = '--production' in sys.argv
    
    if use_production:
        # 使用Waitress作为WSGI服务器 (Windows环境)
        try:
            from waitress import serve
            import multiprocessing
            
            host = '0.0.0.0'
            port = int(os.environ.get('PORT', 5000))
            
            # 根据CPU核心数确定线程数
            num_threads = int(os.environ.get('WAITRESS_THREADS', 
                                        multiprocessing.cpu_count() * 2))
            
            info(f"使用Waitress服务器启动 (生产环境): host={host}, port={port}, threads={num_threads}")
            info(f"Waitress将允许多达 {num_threads} 个并发连接")
            
            # 启动Waitress服务器
            serve(
                app,
                host=host,
                port=port,
                threads=num_threads,
                url_scheme='http'
            )
        except ImportError:
            error("缺少waitress包，请先安装: pip install waitress", exc_info=True)
            sys.exit(1)
        except Exception as e:
            error(f"Waitress服务器启动失败: {str(e)}", exc_info=True)
    else:
        # 使用Flask开发服务器启动（开发环境）
        host = '0.0.0.0'
        port = int(os.environ.get('PORT', 5000))
        debug = app.config.get('DEBUG', True)
        
        info(f"使用Flask开发服务器启动 (开发环境): host={host}, port={port}, debug={debug}")
        try:
            app.run(
                host=host,
                port=port,
                debug=debug
            )
        except Exception as e:
            error(f"服务器启动失败: {str(e)}", exc_info=True)
