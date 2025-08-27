from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Column, Integer, String, DateTime, func

# 从父级__init__.py导入db实例
from . import db

# 保险公司信息模型
class InsuranceCompanyInfo(db.Model):
    
    __tablename__ = 'insurance_company_info'
    
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(255), nullable=False, comment='公司名称')
    registered_place = db.Column(db.String(255), comment='注册地')
    registered_capital = db.Column(db.String(100), comment='注册资本')
    total_assets = db.Column(db.String(100), comment='总资产')
    net_profit = db.Column(db.String(100), comment='净利润')
    net_profit_rate = db.Column(db.String(50), comment='净利润率')
    net_assets = db.Column(db.String(100), comment='净资产')
    simple_roe = db.Column(db.String(50), comment='简单 ROE（净资产收益率）')
    comprehensive_investment_return_rate = db.Column(db.String(50), comment='综合投资收益率')
    average_investment_return_rate_last_three_years = db.Column(db.String(50), comment='近三年平均投资收益率')
    average_comprehensive_investment_return_rate_last_three_years = db.Column(db.String(50), comment='近三年平均综合投资收益率')
    auto_insurance_underwriting_profit = db.Column(db.String(100), comment='车险承保利润')
    non_auto_insurance_underwriting_profit = db.Column(db.String(100), comment='非车险承保利润')
    total_underwriting_profit = db.Column(db.String(100), comment='合计承保利润')
    insurance_business_income = db.Column(db.String(100), comment='保险业务收入')
    written_premium = db.Column(db.String(100), comment='签单保费')
    auto_insurance_written_premium = db.Column(db.String(100), comment='车险签单保费')
    non_auto_insurance_ratio = db.Column(db.String(50), comment='非车占比')
    average_premium_per_vehicle = db.Column(db.String(50), comment='车均保费')
    comprehensive_cost_rate = db.Column(db.String(50), comment='综合成本率')
    comprehensive_expense_rate = db.Column(db.String(50), comment='综合费用率')
    comprehensive_payout_rate = db.Column(db.String(50), comment='综合赔付率')
    fees_and_commissions_ratio = db.Column(db.String(50), comment='手续费及佣金占比')
    business_management_fee_ratio = db.Column(db.String(50), comment='业务管理费占比')
    risk_rating = db.Column(db.String(50), comment='风险评级')
    solvency_ratio = db.Column(db.String(50), comment='偿付能力充足率')
    corporate_governance_rating = db.Column(db.String(50), comment='公司治理评级')
    service_quality_ranking = db.Column(db.String(50), comment='服务质量排名')
    characteristic_projects = db.Column(db.String(500), comment='特色项目')
    processing_tools = db.Column(db.String(50), comment='处理工具标识，如dify、coze等')
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp(), comment='创建时间')
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp(), comment='更新时间')
    
    def to_dict(self):
        
        """转换为字典"""
        return {
            'id': self.id,
            'company_name': self.company_name,
            'registered_place': self.registered_place,
            'registered_capital': self.registered_capital,
            'total_assets': self.total_assets,
            'net_profit': self.net_profit,
            'net_profit_rate': self.net_profit_rate,
            'net_assets': self.net_assets,
            'simple_roe': self.simple_roe,
            'comprehensive_investment_return_rate': self.comprehensive_investment_return_rate,
            'average_investment_return_rate_last_three_years': self.average_investment_return_rate_last_three_years,
            'average_comprehensive_investment_return_rate_last_three_years': self.average_comprehensive_investment_return_rate_last_three_years,
            'auto_insurance_underwriting_profit': self.auto_insurance_underwriting_profit,
            'non_auto_insurance_underwriting_profit': self.non_auto_insurance_underwriting_profit,
            'total_underwriting_profit': self.total_underwriting_profit,
            'insurance_business_income': self.insurance_business_income,
            'written_premium': self.written_premium,
            'auto_insurance_written_premium': self.auto_insurance_written_premium,
            'non_auto_insurance_ratio': self.non_auto_insurance_ratio,
            'average_premium_per_vehicle': self.average_premium_per_vehicle,
            'comprehensive_cost_rate': self.comprehensive_cost_rate,
            'comprehensive_expense_rate': self.comprehensive_expense_rate,
            'comprehensive_payout_rate': self.comprehensive_payout_rate,
            'fees_and_commissions_ratio': self.fees_and_commissions_ratio,
            'business_management_fee_ratio': self.business_management_fee_ratio,
            'risk_rating': self.risk_rating,
            'solvency_ratio': self.solvency_ratio,
            'corporate_governance_rating': self.corporate_governance_rating,
            'service_quality_ranking': self.service_quality_ranking,
            'characteristic_projects': self.characteristic_projects,
            'processing_tools': self.processing_tools,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
    def __repr__(self):
        return f'<InsuranceCompanyInfo {self.company_name}>'
    
# 保险行业信息文件上传模型
class InsuranceInformationFileUpload(db.Model):
    
    __tablename__ = 'insurance_information_file_uploads'
    
    id = db.Column(db.Integer, primary_key=True)
    # 原始文件名
    filename = db.Column(db.String(255), nullable=False, comment='原始文件名')
    # 新文件名
    new_filename = db.Column(db.String(255), nullable=False, comment='新文件名')
    # 文件路径
    file_path = db.Column(db.String(500), nullable=False, comment='文件路径')
    # 文件格式
    file_format = db.Column(db.String(20), nullable=False, comment='文件格式')
    # 文件大小（字节）
    file_size = db.Column(db.Integer, comment='文件大小（字节）')
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp(), comment='创建时间')
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp(), comment='更新时间')
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'filename': self.filename,
            'new_filename': self.new_filename,
            'file_path': self.file_path,
            'file_format': self.file_format,
            'file_size': self.file_size,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<InsuranceInformationFileUpload {self.filename}>'