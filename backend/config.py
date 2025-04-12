import os

# 基础路径配置
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 数据库配置
SQLALCHEMY_DATABASE_URL = "sqlite:///./qianxin.db"

# 摄像头与视频配置
CAMERA = 0
VIRTUAL = 1
FPS_DEFAULT = 30

# 文件路径配置
PICTURE_DIR = os.path.join(BASE_DIR, "images")
FALL_RECORD_FILE = os.path.join(BASE_DIR, "fall_record.json")

# 视频配置
VIDEO_DIR = os.path.join(BASE_DIR, "videos")
TEST_VIDEO = os.path.join(VIDEO_DIR, "fall_test.mp4")  # 测试视频路径
USE_VIDEO = False  # 是否使用测试视频代替摄像头

# hikCamera配置
HIK_CAMERA_ENABLED = False                     # 是否启用海康摄像头模拟
HIK_OUTPUT_DIR = 'backend/pic/-'           # 海康摄像头输出目录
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
