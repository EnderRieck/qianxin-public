import os
import shutil
from config import PICTURE_BASE_DIR, PICTURE_DIR, HIK_OUTPUT_DIR

def move_images():
    """移动图片文件到新的目录结构"""
    # 确保目标目录存在
    os.makedirs(PICTURE_DIR, exist_ok=True)
    os.makedirs(HIK_OUTPUT_DIR, exist_ok=True)
    
    # 移动普通图片
    old_images_dir = os.path.join(os.path.dirname(__file__), "images")
    if os.path.exists(old_images_dir):
        for file in os.listdir(old_images_dir):
            src = os.path.join(old_images_dir, file)
            dst = os.path.join(PICTURE_DIR, file)
            if os.path.isfile(src):
                shutil.move(src, dst)
                print(f"移动文件: {src} -> {dst}")
    
    # 移动海康摄像头图片
    old_hik_dir = os.path.join(os.path.dirname(__file__), "pic", "hik")
    if os.path.exists(old_hik_dir):
        for file in os.listdir(old_hik_dir):
            src = os.path.join(old_hik_dir, file)
            dst = os.path.join(HIK_OUTPUT_DIR, file)
            if os.path.isfile(src):
                shutil.move(src, dst)
                print(f"移动文件: {src} -> {dst}")
    
    print("图片移动完成!")

if __name__ == "__main__":
    move_images() 