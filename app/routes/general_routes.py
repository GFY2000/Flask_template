# 文件上传接口
import requests
import time
import os
import datetime
from config.config import Config
from flask import Blueprint, request, jsonify
from . import general_bp
from app.models.Insurance_information import InsuranceInformationFileUpload
from app.models import db
from utils.logger import info, error, debug, warning

UPLOAD_FILE = Config.UPLOAD_FOLDER

# 文件上传接口
@general_bp.route('/upload_file', methods=['POST'])
def upload_file():
    """文件上传接口 - 使用form_data方式，并保存到保险行业信息上传模型"""
    try:
        # 检查是否有文件上传
        if 'file' not in request.files:
            return jsonify({"Code": 400, "Message": "未找到文件", "Data": ""}), 400
        
        file = request.files['file']
        
        info(f"接收到文件: {file.filename}")
        
        if file.filename == '' or file.filename is None:
            return jsonify({"Code": 400, "Message": "未选择文件", "Data": ""}), 400
        
        # 确保上传目录存在
        if not os.path.exists(UPLOAD_FILE):
            os.makedirs(UPLOAD_FILE, exist_ok=True)
            
        # 获取原始文件名和扩展名
        original_filename = file.filename
        filename, file_extension = os.path.splitext(original_filename)
        
        # 使用当前时间戳创建新文件名
        timestamp = int(time.time())
        new_filename = f"bxhyxx_{timestamp}{file_extension}"
        
        # 保存文件到指定目录
        file_path = os.path.join(UPLOAD_FILE, new_filename)
        file.save(file_path)
        
        # 获取文件大小
        file_size = os.path.getsize(file_path)
        
        # 生成上传时间
        upload_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        file_path = file_path.replace('\\', '/')  # 确保路径格式正确
        
        # 创建数据库记录
        file_upload = InsuranceInformationFileUpload(
            filename=original_filename,
            new_filename=new_filename,
            file_path=file_path,
            file_format=file_extension.replace('.', ''),  # 去掉扩展名前的点号
            file_size=file_size
        )
        
        # 保存到数据库
        db.session.add(file_upload)
        db.session.commit()
        
        return jsonify({
            "Code": 200, 
            "Message": "文件上传成功", 
            "Data": {
                "id": file_upload.id,
                "original_filename": original_filename,
                "new_filename": new_filename,
                "file_path": file_path,
                "file_format": file_extension.replace('.', ''),
                "file_size": file_size,
                "upload_time": upload_time
            }
        }), 200
    
    except Exception as e:
        # 如果发生错误，回滚数据库会话
        db.session.rollback()
        # print(f"Error in upload_file: {str(e)}")
        error(f"文件上传失败: {str(e)}", exc_info=True)
        # 返回错误信息
        return jsonify({"Code": 500, "Message": str(e), "Data": ""}), 500

# 获取文件列表接口
@general_bp.route('/file_list', methods=['GET'])
def file_list():
    """获取文件列表接口"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)

        # 分页查询
        pagination = InsuranceInformationFileUpload.query.order_by(InsuranceInformationFileUpload.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        file_list = []
        for file in pagination.items:
            file_list.append({
                "id": file.id,
                "original_filename": file.filename,
                "new_filename": file.new_filename,
                "file_path": file.file_path,
                "file_format": file.file_format,
                "file_size": file.file_size,
                "created_at": file.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "updated_at": file.updated_at.strftime("%Y-%m-%d %H:%M:%S")
            })
            
        response_data = {
            "data": file_list,
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": pagination.total,
                "pages": pagination.pages,
                "has_next": pagination.has_next,
                "has_prev": pagination.has_prev
            },
        }

        return jsonify({"Code": 200, "Message": "文件列表获取成功", "Data": response_data}), 200

    except Exception as e:
        # print(f"Error in file_list: {str(e)}")
        error(f"获取文件列表失败: {str(e)}", exc_info=True)
        # 返回错误信息
        return jsonify({"Code": 500, "Message": str(e), "Data": ""}), 500
    
# 删除文件接口
@general_bp.route('/delete_file/<int:file_id>', methods=['POST'])
def delete_file(file_id):
    """删除文件接口"""
    try:
        # 查询文件记录
        file_record = InsuranceInformationFileUpload.query.get(file_id)
        
        if not file_record:
            return jsonify({"Code": 404, "Message": "文件未找到", "Data": ""}), 404
        
        # 删除文件记录
        db.session.delete(file_record)
        db.session.commit()
        
        # 删除实际文件
        file_path = file_record.file_path
        if os.path.exists(file_path):
            os.remove(file_path)
        
        return jsonify({"Code": 200, "Message": "文件删除成功", "Data": ""}), 200
    
    except Exception as e:
        db.session.rollback()
        # print(f"Error in delete_file: {str(e)}")
        error(f"文件删除失败: {str(e)}", exc_info=True)
        # 返回错误信息
        return jsonify({"Code": 500, "Message": str(e), "Data": ""}), 500