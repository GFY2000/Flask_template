#!/usr/bin/env python3
"""
Gunicorn WSGI服务器配置
"""

import multiprocessing
import os
from utils.logger import info

# 绑定的IP和端口
bind = "0.0.0.0:" + os.environ.get("PORT", "5000")

# 工作模式 - worker进程数
# 建议的workers数量是(2 x $num_cores) + 1
# 自动检测CPU核心数并设置合适的工作进程数
workers = int(os.environ.get("GUNICORN_WORKERS", multiprocessing.cpu_count() * 2 + 1))

# 每个worker的线程数
threads = int(os.environ.get("GUNICORN_THREADS", 4))

# 工作进程类型
worker_class = "gthread"  # 使用线程支持并发

# 超时时间(秒)
timeout = 120

# 重启机制：当代码变更时，worker将重启
reload = os.environ.get("FLASK_ENV") == "development"

# 守护进程模式
daemon = False

# 日志配置
accesslog = "./logs/gunicorn_access.log"
errorlog = "./logs/gunicorn_error.log"
loglevel = "info"

# 预加载应用以提高性能
preload_app = True

# Gunicorn启动时调用
def on_starting(server):
    info("Gunicorn 服务器启动中...")

# 当一个worker启动时调用
def on_worker_init(worker):
    info(f"Worker {worker.pid} 已初始化")

# 当一个worker退出时调用
def worker_exit(server, worker):
    info(f"Worker {worker.pid} 已退出")
