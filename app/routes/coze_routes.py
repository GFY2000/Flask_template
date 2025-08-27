# 从config中获取Coze Token
from config.config import Config
from utils.coze import upload_file, extract_info_from_coze
from flask import request, jsonify
import os
from utils.database import write_insurance_info
from . import coze_bp
from utils.logger import info, error, debug, warning

COZE_TOKEN = Config.COZE_TOKEN
@coze_bp.route('/insurance_information_extraction', methods=['POST'])
def insurance_information_extraction():
    """保险信息提取接口"""
    try:
        if not request.is_json:
            return jsonify({"Code": 400, "Message": "Content-Type必须是application/json", "Data": ""}), 400
        
        data = request.json
        file_path = data.get('file_path')
        
        if not file_path or not os.path.exists(file_path):
            return jsonify({"Code": 400, "Message": "文件路径无效或文件不存在", "Data": ""}), 400
        
        # 上传文件到Coze
        file_id = upload_file(file_path, COZE_TOKEN)
        
        # print(f"Uploaded file ID: {file_id}")
        info(f"文件上传成功，file_id: {file_id}")
        
        # 调用Coze信息提取接口
        extracted_data = extract_info_from_coze(file_id, COZE_TOKEN)
        
        # print(f"Extracted data: {extracted_data}")
        info(f"信息提取成功: {extracted_data}")
        
        # 将提取的数据写入数据库
        write_insurance_info(extracted_data)
        
        return jsonify({"Code": 200, "Message": "保险信息提取成功", "Data": extracted_data}), 200
    
    except Exception as e:
        return jsonify({"Code": 500, "Message": str(e), "Data": ""}), 500