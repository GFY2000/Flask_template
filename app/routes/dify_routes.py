from flask import request, jsonify, send_file
from app import db
from app.models import InsuranceCompanyInfo, InsuranceInformationFileUpload
from . import dify_bp
import os
import pandas as pd
import datetime
import json
import requests
from utils.database import write_insurance_info
from utils.logger import info, error, debug, warning
import requests
from config.config import Config

# DIFY密钥
DIFY_TOKEN = Config.DIFY_TOKEN

# URL前缀
URL_PREFIX = Config.URL_PREFIX

# DIFY的URL前缀
DIFY_URL_PREFIX = Config.DIFY_URL_PREFIX

# json数据标准化接口 (dify)
@dify_bp.route('/standardize_json', methods=['POST'])
def standardize_json():
    try:
        # print(request.json)
        # # 获取text字段的内容
        # original_data = request.json
        # text_data = original_data.get("text", "")
        # 从params中获取text字段
        text_data = request.args.get("text", "")
        
        
        if not text_data:
            return jsonify({"Code": 400, "Message": "text字段为空", "Data": ""}), 400
        
        # 检查text_data的类型
        if isinstance(text_data, dict):
            # 如果已经是字典，直接返回
            return jsonify({"Code": 200, "Message": "数据已是标准JSON格式", "Data": text_data}), 200
        elif isinstance(text_data, str):
            # 如果是字符串，进行处理
            cleaned_str = text_data.strip()
            
            # 去除首尾的```json或```
            if cleaned_str.startswith("```json"):
                cleaned_str = cleaned_str[len("```json"):].strip()
            elif cleaned_str.startswith("```"):
                cleaned_str = cleaned_str[len("```"):].strip()
                
            if cleaned_str.endswith("```"):
                cleaned_str = cleaned_str[:-len("```")].strip()
            
            # 解析为标准JSON
            try:
                standard_json = json.loads(cleaned_str)
                info(f"标准化JSON数据: {standard_json}")
                # 在standard_json中加一个新的元素processing_tools,值为dify
                standard_json['processing_tools'] = 'dify'
                # 将结果存入数据库
                write_insurance_info(standard_json)  # 如果需要存入数据库，可以调用此函数
                return jsonify({"Code": 200, "Message": "处理成功", "Data": standard_json}), 200
            except json.JSONDecodeError as e:
                return jsonify({"Code": 400, "Message": f"JSON解析失败：{str(e)}", "Data": ""}), 400
        else:
            # 其他类型，尝试直接返回
            return jsonify({"Code": 200, "Message": "数据处理完成", "Data": text_data}), 200
            
    except Exception as e:
        return jsonify({"Code": 500, "Message": f"服务器错误：{str(e)}", "Data": ""}), 500

# 输出的excel文件下载接口 (dify)
@dify_bp.route('/download/<filename>')
def download_file(filename):
    """下载文件"""
    try:
        output_dir = os.path.join(os.getcwd(), 'output')
        file_path = os.path.join(output_dir, filename)
        
        if not os.path.exists(file_path):
            return jsonify({"Code": 404, "Message": "文件不存在", "Data": ""}), 404
        
        return send_file(file_path, as_attachment=True, download_name=filename)
    except Exception as e:
        return jsonify({"Code": 500, "Message": str(e), "Data": ""}), 500

# 获取保险公司信息接口 (dify)
@dify_bp.route('/insurance_info', methods=['GET'])
def get_insurance_info():
    """获取保险公司信息"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # 分页查询
        pagination = InsuranceCompanyInfo.query.order_by(InsuranceCompanyInfo.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        companies = [company.to_dict() for company in pagination.items]
        
        # 获取所有可用的字段信息
        if companies:
            available_fields = list(companies[0].keys())
        else:
            # 如果没有数据，提供默认字段列表
            available_fields = list(insurance_info_fields.keys()) + ['id', 'created_at', 'updated_at']
        
        response_data = {
            "data": companies,
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": pagination.total,
                "pages": pagination.pages,
                "has_next": pagination.has_next,
                "has_prev": pagination.has_prev
            },
            "available_fields": available_fields,
            "field_mappings": insurance_info_fields
        }
        
        return jsonify({"Code": 200, "Message": "获取保险公司信息成功", "Data": response_data}), 200
    except Exception as e:
        return jsonify({"Code": 500, "Message": str(e), "Data": ""}), 500

# 保险公司信息数据库字段中文映射
insurance_info_fields = {
    "id": "ID",
    "company_name": "公司名称",
    "registered_place": "注册地",
    "registered_capital": "注册资本",
    "total_assets": "总资产",
    "net_profit": "净利润",
    "net_profit_rate": "净利润率",
    "net_assets": "净资产",
    "simple_roe": "简单 ROE（净资产收益率）",
    "comprehensive_investment_return_rate": "综合投资回报率",
    "average_investment_return_rate_last_three_years": "近三年平均投资回报率",
    "average_comprehensive_investment_return_rate_last_three_years": "近三年平均综合投资回报率",
    "auto_insurance_underwriting_profit": "车险承保利润",
    "non_auto_insurance_underwriting_profit": "非车险承保利润",
    "total_underwriting_profit": "合计承保利润",
    "insurance_business_income": "保险业务收入",
    "written_premium": "签单保费",
    "auto_insurance_written_premium": "车险签单保费",
    "non_auto_insurance_ratio": "非车占比",
    "average_premium_per_vehicle": "车均保费",
    "comprehensive_cost_rate": "综合成本率",
    "comprehensive_expense_rate": "综合费用率",
    "comprehensive_payout_rate": "综合赔付率",
    "fees_and_commissions_ratio": "手续费及佣金占比",
    "business_management_fee_ratio": "业务管理费占比",
    "risk_rating": "风险评级",
    "solvency_ratio": "偿付能力充足率",
    "corporate_governance_rating": "公司治理评级",
    "service_quality_ranking": "服务质量排名",
    "characteristic_projects": "特色项目",
    "processing_tools": "处理工具标识，如dify、coze等",
    "created_at": "创建时间",
    "updated_at": "更新时间"
}    
    
# 选择部分保险公司信息合并成CSV文件接口 (dify)
@dify_bp.route('/merge_insurance_info', methods=['POST'])
def merge_insurance_info():
    """合并保险公司信息为CSV文件，支持自定义选择导出的列"""
    try:
        data = request.json
        selected_ids = data.get('selected_ids', [])
        selected_fields = data.get('selected_fields', [])  # 新增参数，用于指定需要导出的字段
        
        if not selected_ids:
            return jsonify({"Code": 400, "Message": "未选择任何保险公司", "Data": ""}), 400
        
        # 查询选中的保险公司信息
        companies = InsuranceCompanyInfo.query.filter(InsuranceCompanyInfo.id.in_(selected_ids)).all()
        
        if not companies:
            return jsonify({"Code": 404, "Message": "未找到选中的保险公司", "Data": ""}), 404
        
        # 转换为DataFrame
        df = pd.DataFrame([company.to_dict() for company in companies])
        
        # 如果指定了字段，则只选择这些字段
        if selected_fields:
            # 确保id字段始终存在
            if 'id' not in selected_fields:
                selected_fields.insert(0, 'id')
            # 过滤字段，只保留存在于DataFrame中的字段
            valid_fields = [field for field in selected_fields if field in df.columns]
            if valid_fields:
                df = df[valid_fields]
        
        # 将字段名替换为中文映射
        chinese_columns = {}
        for col in df.columns:
            chinese_columns[col] = insurance_info_fields.get(col, col)
        df.rename(columns=chinese_columns, inplace=True)
        
        # 保存为CSV文件
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = os.path.join(os.getcwd(), 'output') 
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        csv_file_path = os.path.join(output_dir, f'保险公司信息整合_{timestamp}.csv')
        df.to_csv(csv_file_path, index=False, encoding='utf-8-sig')
        
        # 返回下载链接
        response_data = { 
            "file_path": csv_file_path,
            "download_url": f"{URL_PREFIX}/dify/download/{os.path.basename(csv_file_path)}",
            "file_format": "CSV",
            "saved_rows": len(df),
            "saved_columns": len(df.columns),
            "columns": df.columns.tolist(),
            "timestamp": timestamp
        }
        
        return jsonify({"Code": 200, "Message": "保险公司信息合并成功", "Data": response_data}), 200
    except Exception as e:
        return jsonify({"Code": 500, "Message": str(e), "Data": ""}), 500
            
# 选择一段时间内的保险公司信息合并成CSV文件接口 (dify)
@dify_bp.route('/merge_insurance_info_by_date', methods=['POST'])
def merge_insurance_info_by_date():
    """合并指定时间段内的保险公司信息为CSV文件"""
    try:
        data = request.json
        print("Received data:", data)
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        selected_fields = data.get('selected_fields', [])  # 用于指定需要导出的字段
        file_format = data.get('file_format', 'csv').lower()  # 新增参数，支持导出不同格式
        
        if not start_date or not end_date:
            return jsonify({"Code": 400, "Message": "请提供开始和结束日期", "Data": ""}), 400
        
        # 转换日期格式，支持多种日期格式
        try:
            # 尝试不同的日期格式
            date_formats = [
                "%Y-%m-%dT%H:%M",       # ISO格式带T的日期时间（2025-07-28T16:00）
                "%Y-%m-%d %H:%M:%S",     # 标准日期时间（2025-07-28 16:00:00）
                "%Y-%m-%d",              # 只有日期（2025-07-28）
                "%Y/%m/%d %H:%M:%S",     # 斜杠分隔日期时间（2025/07/28 16:00:00）
                "%Y/%m/%d",              # 斜杠分隔只有日期（2025/07/28）
                "%Y-%m-%d %H:%M",        # 标准日期时间不含秒（2025-07-28 16:00）
                "%Y/%m/%d %H:%M"         # 斜杠分隔日期时间不含秒（2025/07/28 16:00）
            ]
            
            # 记录原始日期字符串，便于调试
            info(f"原始开始日期字符串: {start_date}")
            info(f"原始结束日期字符串: {end_date}")
            
            # 尝试转换开始日期
            start_date_converted = False
            for date_format in date_formats:
                try:
                    start_date = datetime.datetime.strptime(start_date, date_format)
                    info(f"成功转换开始日期，使用格式: {date_format}")
                    start_date_converted = True
                    break
                except ValueError:
                    continue
            
            # 尝试转换结束日期
            end_date_converted = False
            for date_format in date_formats:
                try:
                    end_date = datetime.datetime.strptime(end_date, date_format)
                    info(f"成功转换结束日期，使用格式: {date_format}")
                    end_date_converted = True
                    break
                except ValueError:
                    continue
                    
            # 如果日期仍未成功转换，则抛出异常
            if not start_date_converted or not end_date_converted:
                error_msg = []
                if not start_date_converted:
                    error_msg.append(f"无法解析开始日期: {start_date}")
                if not end_date_converted:
                    error_msg.append(f"无法解析结束日期: {end_date}")
                raise ValueError(", ".join(error_msg))
                
            # 如果只提供了日期部分（没有时间），则为开始日期设置为当天开始，结束日期设置为当天结束
            if start_date.hour == 0 and start_date.minute == 0 and start_date.second == 0:
                start_date = start_date.replace(hour=0, minute=0, second=0)
            
            if end_date.hour == 0 and end_date.minute == 0 and end_date.second == 0:
                end_date = end_date.replace(hour=23, minute=59, second=59)
                
        except ValueError as e:
            error(f"日期格式解析错误: {str(e)}")
            return jsonify({"Code": 400, "Message": f"日期格式错误: {str(e)}。支持的格式有：YYYY-MM-DDThh:mm, YYYY-MM-DD HH:MM:SS, YYYY-MM-DD, YYYY/MM/DD HH:MM:SS, YYYY/MM/DD, YYYY-MM-DD HH:MM, YYYY/MM/DD HH:MM", "Data": ""}), 400

        info(f"按时间段导出数据，开始时间：{start_date}，结束时间：{end_date}")
        
        # 查询指定时间段内的保险公司信息
        query = InsuranceCompanyInfo.query.filter(
            InsuranceCompanyInfo.created_at >= start_date,
            InsuranceCompanyInfo.created_at <= end_date
        )
        
        # 增加排序功能，默认按创建时间排序
        sort_by = data.get('sort_by', 'created_at')
        sort_order = data.get('sort_order', 'desc')
        
        # 安全地应用排序
        if hasattr(InsuranceCompanyInfo, sort_by):
            sort_attr = getattr(InsuranceCompanyInfo, sort_by)
            if sort_order.lower() == 'desc':
                query = query.order_by(sort_attr.desc())
            else:
                query = query.order_by(sort_attr.asc())
        else:
            # 默认排序
            query = query.order_by(InsuranceCompanyInfo.created_at.desc())
        
        companies = query.all()
        
        if not companies:
            return jsonify({"Code": 404, "Message": "在指定时间段内未找到保险公司信息", "Data": ""}), 404
        
        # 转换为DataFrame
        df = pd.DataFrame([company.to_dict() for company in companies])
        
        # 如果指定了字段，则只选择这些字段
        if selected_fields:
            # 确保id字段始终存在
            if 'id' not in selected_fields:
                selected_fields.insert(0, 'id')
            # 过滤字段，只保留存在于DataFrame中的字段
            valid_fields = [field for field in selected_fields if field in df.columns]
            if valid_fields:
                df = df[valid_fields]
        
        # 将字段名替换为中文映射
        chinese_columns = {}
        for col in df.columns:
            chinese_columns[col] = insurance_info_fields.get(col, col)
        df.rename(columns=chinese_columns, inplace=True)
        
        # 保存文件
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = os.path.join(os.getcwd(), 'output') 
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        # 根据文件格式选择保存方式
        file_path = os.path.join(output_dir, f'保险公司信息整合_{timestamp}')
        
        if file_format == 'xlsx' or file_format == 'excel':
            file_path += '.xlsx'
            df.to_excel(file_path, index=False, engine='openpyxl')
            file_format = 'XLSX'
        else:  # 默认为CSV
            file_path += '.csv'
            df.to_csv(file_path, index=False, encoding='utf-8-sig')
            file_format = 'CSV'
        
        # 返回下载链接
        response_data = {
            "file_path": file_path,
            "download_url": f"{URL_PREFIX}/dify/download/{os.path.basename(file_path)}",
            "file_format": file_format,
            "saved_rows": len(df),
            "saved_columns": len(df.columns),
            "columns": df.columns.tolist(),
            "timestamp": timestamp,
            "date_range": {
                "start_date": start_date.strftime("%Y-%m-%d %H:%M:%S"),
                "end_date": end_date.strftime("%Y-%m-%d %H:%M:%S"),
                "total_days": (end_date - start_date).days + 1
            }
        }
        
        info(f"导出完成，共导出 {len(df)} 条记录，{len(df.columns)} 个字段")
        return jsonify({"Code": 200, "Message": "保险公司信息合并成功", "Data": response_data}), 200
    except Exception as e:
        error(f"导出数据时发生错误: {str(e)}", exc_info=True)
        return jsonify({"Code": 500, "Message": f"导出失败: {str(e)}", "Data": ""}), 500

# 上传文件到Dify
def upload_file(file_path, user):
    upload_url = f"{DIFY_URL_PREFIX}/files/upload"
    headers = {
        "Authorization": f"Bearer {DIFY_TOKEN}",
    }
    
    debug(f"Dify Token: {DIFY_TOKEN}")
    info(f"上传文件路径: {file_path}")
    try:
        info("开始上传文件...")
        
        # 获取文件名
        filename = os.path.basename(file_path)
        
        # 根据文件扩展名确定MIME类型
        file_ext = os.path.splitext(filename)[1].lower()
        if file_ext == '.pdf':
            mime_type = 'application/pdf'
        elif file_ext in ['.png', '.jpeg', '.jpg', '.webp', '.gif']:
            mime_type = f'image/{file_ext[1:]}'  # 去掉点号
            if file_ext == '.jpg':
                mime_type = 'image/jpeg'
        else:
            mime_type = 'application/octet-stream'  # 默认类型
        
        with open(file_path, 'rb') as file:
            files = {
                'file': (filename, file, mime_type)  # 按照API要求设置文件名和MIME类型
            }
            data = {
                "user": user  # 直接作为form数据
            }
            
            response = requests.post(upload_url, headers=headers, files=files, data=data)
            if response.status_code == 201:  # 201 表示创建成功
                info("文件上传成功")
                return response.json().get("id")  # 获取上传的文件 ID
            else:
                error(f"文件上传失败，状态码: {response.status_code}")
                error(f"响应内容: {response.text}")
                return None
    except Exception as e:
        error(f"文件上传过程中发生错误: {str(e)}", exc_info=True)
        return None

# 调用Dify工作流
def run_workflow(file_id, user, response_mode="blocking"):
    workflow_url = f"{DIFY_URL_PREFIX}/workflows/run"
    headers = {
        "Authorization": f"Bearer {DIFY_TOKEN}",
        "Content-Type": "application/json"
    }
    
    info(f"处理文件ID: {file_id}")

    data = {
        "inputs": {
            "input_file": {
                "transfer_method": "local_file",
                "upload_file_id": file_id,
                "type": "document"
            }
        },
        "response_mode": response_mode,
        "user": user
    }

    try:
        info("开始运行工作流...")
        response = requests.post(workflow_url, headers=headers, json=data)
        if response.status_code == 200:
            info("工作流执行成功")
            return response.json()
        else:
            error(f"工作流执行失败，状态码: {response.status_code}")
            error(f"响应内容: {response.text}")
            # return {"status": "error", "message": f"Failed to execute workflow, status code: {response.status_code}"}
            return {"data": {"status": "failed", "error": f"工作流执行失败, 状态码: {response.status_code}, 响应内容: {response.text}"}}
    except Exception as e:
        error(f"工作流执行过程中发生错误: {str(e)}", exc_info=True)
        return {"data": {"status": "failed", "error": str(e)}}

# 调用dify保险行业信息提取工作流接口
@dify_bp.route('/insurance_information_extraction', methods=['POST'])
def insurance_information_extraction():
    """保险信息提取接口"""
    try:
        if not request.is_json:
            return jsonify({"Code": 400, "Message": "Content-Type必须是application/json", "Data": ""}), 400
        
        data = request.json
        file_path = data.get('file_path')
        
        if not file_path or not os.path.exists(file_path):
            return jsonify({"Code": 400, "Message": "文件路径无效或文件不存在", "Data": ""}), 400
        
        # 上传文件到Dify
        file_id = upload_file(file_path, DIFY_TOKEN)
        
        if not file_id:
            return jsonify({"Code": 500, "Message": "文件上传失败", "Data": ""}), 500
        
        info(f"上传的文件ID: {file_id}")
        
        # 调用Dify工作流
        result = run_workflow(file_id, DIFY_TOKEN)

        if result.get("data").get("status") == "failed":
            error(f"保险信息提取失败: {result.get('data').get('error')}")
            return jsonify({"Code": 500, "Message": "保险信息提取失败: " + result.get("data").get("error"), "Data": ""}), 500

        info(f"提取的数据: {result}")
        
        # 将提取的数据写入数据库
        # write_insurance_info(result["data"]["outputs"]["Data"])
        
        return jsonify({"Code": 200, "Message": "保险信息提取成功", "Data": result}), 200
    
    except Exception as e:
        return jsonify({"Code": 500, "Message": str(e), "Data": ""}), 500