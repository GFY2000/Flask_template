from app import db
from datetime import datetime

# 导出db实例供其他模型文件使用
__all__ = ['db', 'InsuranceCompanyInfo', 'InsuranceInformationFileUpload']


# 在文件末尾导入其他模型，避免循环导入
from .Insurance_information import InsuranceCompanyInfo, InsuranceInformationFileUpload
