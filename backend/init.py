import os
import shutil
from database import Base, engine
from models import FallRecord
from config import (
    PICTURE_BASE_DIR,
    PICTURE_DIR,
    VIDEO_DIR,
    HIK_OUTPUT_DIR,
    HIK_CAMERA_ENABLED,
    SQLALCHEMY_DATABASE_URL
)

def init_directories():
    """初始化所有必要的目录"""
    # 创建基础图片目录
    os.makedirs(PICTURE_BASE_DIR, exist_ok=True)
    
    # 创建图片子目录
    os.makedirs(PICTURE_DIR, exist_ok=True)
    
    # 创建视频目录
    os.makedirs(VIDEO_DIR, exist_ok=True)
    
    # 创建海康摄像头输出目录
    if HIK_CAMERA_ENABLED:
        os.makedirs(HIK_OUTPUT_DIR, exist_ok=True)

def clean_folder(directory):
    """清空指定目录下的所有文件"""
    if os.path.exists(directory):
        for file in os.listdir(directory):
            file_path = os.path.join(directory, file)
            if os.path.isfile(file_path):
                os.remove(file_path)
    else:
        os.makedirs(directory)

def init_database():
    """初始化数据库"""
    # 删除旧的数据库文件（如果存在）
    db_path = SQLALCHEMY_DATABASE_URL.replace("sqlite:///", "")
    if os.path.exists(db_path):
        os.remove(db_path)
    
    # 创建新的数据库表
    Base.metadata.create_all(bind=engine)

def main():
    print("开始初始化系统...")
    
    # 初始化数据库
    print("正在初始化数据库...")
    init_database()
    print("数据库初始化完成！")
    
    # 初始化目录
    print("正在初始化目录...")
    init_directories()
    print("目录初始化完成！")
    
    # 清理图片目录
    print("正在清理图片目录...")
    clean_folder(PICTURE_DIR)
    if HIK_CAMERA_ENABLED:
        clean_folder(HIK_OUTPUT_DIR)
    print("图片目录清理完成！")
    
    print("\n初始化完成！")
    print(f"图片基础目录: {PICTURE_BASE_DIR}")
    print(f"普通图片目录: {PICTURE_DIR}")
    print(f"视频目录: {VIDEO_DIR}")
    if HIK_CAMERA_ENABLED:
        print(f"海康摄像头输出目录: {HIK_OUTPUT_DIR}")
    print(f"数据库文件: {SQLALCHEMY_DATABASE_URL.replace('sqlite:///', '')}")

if __name__ == "__main__":
    main()
