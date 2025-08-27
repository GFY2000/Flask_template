#!/usr/bin/env python3
"""
日志工具模块 - 集中管理应用的日志配置
"""

import os
import logging
from logging.handlers import RotatingFileHandler
import datetime

# 日志级别映射
LOG_LEVELS = {
    'debug': logging.DEBUG,
    'info': logging.INFO,
    'warning': logging.WARNING,
    'error': logging.ERROR,
    'critical': logging.CRITICAL
}

class Logger:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, app_name='insurance_info_extraction', level='info'):
        if self._initialized:
            return
        
        self.app_name = app_name
        self.logger = logging.getLogger(app_name)
        self.logger.setLevel(LOG_LEVELS.get(level.lower(), logging.INFO))
        self.logger.propagate = False
        
        # 清除已存在的处理器，避免重复
        if self.logger.handlers:
            self.logger.handlers = []
        
        # 创建日志目录
        log_dir = os.path.join(os.getcwd(), 'logs')
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 设置格式化器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 添加控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # 添加文件处理器 - 常规日志 (10MB大小限制，5个备份)
        app_log_path = os.path.join(log_dir, f'{app_name}.log')
        file_handler = RotatingFileHandler(
            app_log_path, maxBytes=10*1024*1024, backupCount=5, encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        
        # 添加文件处理器 - 错误日志
        error_log_path = os.path.join(log_dir, 'error.log')
        error_handler = RotatingFileHandler(
            error_log_path, maxBytes=10*1024*1024, backupCount=5, encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(formatter)
        self.logger.addHandler(error_handler)
        
        # 添加文件处理器 - 访问日志
        access_log_path = os.path.join(log_dir, 'access.log')
        access_handler = RotatingFileHandler(
            access_log_path, maxBytes=10*1024*1024, backupCount=5, encoding='utf-8'
        )
        access_handler.setLevel(logging.INFO)
        access_handler.setFormatter(formatter)
        self.logger.addHandler(access_handler)
        
        self._initialized = True
        
        # 记录启动日志
        self.logger.info(f"日志系统初始化成功 - 应用名称: {app_name}")
    
    def get_logger(self):
        """获取日志记录器"""
        return self.logger

# 创建默认的日志记录器实例
logger = Logger().get_logger()

# 导出简便方法
def debug(msg, *args, **kwargs):
    logger.debug(msg, *args, **kwargs)

def info(msg, *args, **kwargs):
    logger.info(msg, *args, **kwargs)

def warning(msg, *args, **kwargs):
    logger.warning(msg, *args, **kwargs)

def error(msg, *args, **kwargs):
    logger.error(msg, *args, **kwargs)

def critical(msg, *args, **kwargs):
    logger.critical(msg, *args, **kwargs)

def exception(msg, *args, **kwargs):
    """记录异常信息，包含堆栈跟踪"""
    logger.exception(msg, *args, **kwargs)
