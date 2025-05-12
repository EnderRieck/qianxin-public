import os
import json

# 基础路径配置
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 数据库配置
SQLALCHEMY_DATABASE_URL = "sqlite:///./qianxin.db"

# 摄像头与视频配置
CAMERA = 0
VIRTUAL = 1
FPS_DEFAULT = 30

# 文件路径配置
PICTURE_BASE_DIR = os.path.join(BASE_DIR, "picture")
PICTURE_DIR = os.path.join(PICTURE_BASE_DIR, "images")  # 普通图片目录
FALL_RECORD_FILE = os.path.join(BASE_DIR, "fall_record.json")

# 视频配置
VIDEO_DIR = os.path.join(BASE_DIR, "videos")
TEST_VIDEO = os.path.join(VIDEO_DIR, "fall_test.mp4")  # 测试视频路径
USE_VIDEO = True  # 是否使用测试视频代替摄像头

# hikCamera配置
HIK_CAMERA_ENABLED = False                 # 是否启用海康摄像头模拟
HIK_OUTPUT_DIR = os.path.join(PICTURE_BASE_DIR, "hik")  # 海康摄像头输出目录
HIK_MONITOR_INTERVAL = 1.0                      # 监控间隔(秒)

# 用户及摔倒检测相关配置
USER = "u001"
FALL_TIME = 0.15           # 摔倒所用秒数
INTERVAL = 3             # 两次摔倒检测间隔
RELATIVE_DISTANCE = 0.5    # 头部移动相对距离阈值

# 服务器配置
API_PORT = 8000    # FastAPI服务端口
PORT = 8088        # 检测服务端口

# 进程开关
CAMERA_ON = True
SERVER_ON = True
RECORDER_ON = True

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

def init_fall_record():
    """初始化摔倒记录文件"""
    os.makedirs(os.path.dirname(FALL_RECORD_FILE), exist_ok=True)
    with open(FALL_RECORD_FILE, "w", encoding='utf-8') as f:
        json.dump([], f, indent=4, ensure_ascii=False)

def clean_folder(DIR):
    """文件夹清空"""
    os.makedirs(DIR, exist_ok=True)
    for file in os.listdir(DIR):
        file_path = os.path.join(DIR, file)
        if os.path.isfile(file_path):
            os.remove(file_path)
            
if __name__ == "__main__":
    # 执行初始化操作
    init_directories()
    init_fall_record()
    clean_folder(PICTURE_DIR)
    clean_folder(HIK_OUTPUT_DIR)
    print("初始化完成!")
    print(f"图片基础目录: {PICTURE_BASE_DIR}")
    print(f"普通图片目录: {PICTURE_DIR}")
    print(f"视频目录: {VIDEO_DIR}")
    print(f"摔倒记录文件: {FALL_RECORD_FILE}")
    if HIK_CAMERA_ENABLED:
        print(f"海康摄像头输出目录: {HIK_OUTPUT_DIR}")
