import os
import json
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import PICTURE_DIR, FALL_RECORD_FILE

def init_json_file():
    """初始化fall_record.json为空数组"""
    os.makedirs(os.path.dirname(FALL_RECORD_FILE), exist_ok=True)
    with open(FALL_RECORD_FILE, "w") as f:
        json.dump([], f, indent=4)

def clear_picture_folder():
    """清空并创建picture文件夹"""
    # 确保picture文件夹存在
    os.makedirs(PICTURE_DIR, exist_ok=True)
    
    # 清空文件夹
    for file in os.listdir(PICTURE_DIR):
        file_path = os.path.join(PICTURE_DIR, file)
        if os.path.isfile(file_path):
            os.remove(file_path)

def init_video_folder():
    """创建videos文件夹"""
    videos_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "videos")
    os.makedirs(videos_dir, exist_ok=True)

if __name__ == "__main__":
    # 执行初始化操作
    init_json_file()
    clear_picture_folder()
    init_video_folder()
    print("初始化完成! 请将测试视频放入backend/videos目录下")
    
def init_videos(video_path):
    """初始化视频文件夹"""
    videos_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "videos")
