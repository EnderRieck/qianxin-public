import cv2
import json
import os
import logging
import asyncio
import httpx
import sys
import os
from PIL import Image
from sqlalchemy.orm import Session
from database import SessionLocal
from models import FallRecord
import numpy as np

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import PICTURE_DIR

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def notify_fall_event(record_data):
    async with httpx.AsyncClient() as client:
        try:
            await client.post(
                'http://127.0.0.1:8000/internal/fall-event',
                json={"event": record_data},
                timeout=5.0
            )
        except Exception as e:
            logger.error(f"Failed to notify fall event: {e}")

def save_fall_record(record_time: str, user: str, images: list):
    """保存摔倒记录到数据库"""
    try:
        db = SessionLocal()
        record = FallRecord(
            record_time=record_time,
            user=user,
            is_clicked=False,
            images=images
        )
        db.add(record)
        db.commit()
        logger.info(f"Successfully saved fall record: time={record_time}, user={user}, images={images}")
    except Exception as e:
        logger.error(f"Failed to save fall record: {e}")
        db.rollback()
    finally:
        db.close()

def recorder(rqueue):
    logger.info(f"Recorder started, PICTURE_DIR: {PICTURE_DIR}")
    logger.info(f"PICTURE_DIR exists: {os.path.exists(PICTURE_DIR)}")
    
    # 确保目录存在
    os.makedirs(PICTURE_DIR, exist_ok=True)
    
    while True:
        try:
            record = rqueue.get()
            if not record:
                continue

            time = record[0]
            user = record[1]
            images = []
            
            logger.info(f"Processing record: time={time}, user={user}")
            
            # 检查记录数据
            if len(record) < 5:  # 需要3张图片 + 时间 + 用户
                logger.error(f"Invalid record data: length={len(record)}")
                continue
            
            # 保存图片
            for i in range(3):
                try:
                    filename = f"{user}-{time}-{(i+1):03d}.jpg"
                    path = os.path.join(PICTURE_DIR, filename)
                    logger.info(f"Saving image {i+1}: {path}")
                    
                    img = record[i+2]
                    if img is None:
                        logger.error(f"Image {i+1} is None")
                        continue
                        
                    # 检查图片数据
                    if not isinstance(img, np.ndarray):
                        logger.error(f"Invalid image data type: {type(img)}")
                        continue
                        
                    if img.size == 0:
                        logger.error(f"Empty image data")
                        continue
                        
                    # 检查图片尺寸
                    height, width = img.shape[:2]
                    if height == 0 or width == 0:
                        logger.error(f"Invalid image dimensions: {width}x{height}")
                        continue
                    
                    # 转换颜色空间
                    try:
                        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                    except Exception as e:
                        logger.error(f"Failed to convert color space: {e}")
                        continue
                    
                    # 保存图片
                    try:
                        # 确保目录存在
                        os.makedirs(os.path.dirname(path), exist_ok=True)
                        
                        # 保存图片
                        Image.fromarray(img_rgb).save(path)
                        
                        # 验证文件是否创建成功
                        if not os.path.exists(path):
                            logger.error(f"Failed to save image {i+1}: File not created")
                            continue
                            
                        # 检查文件大小
                        file_size = os.path.getsize(path)
                        if file_size == 0:
                            logger.error(f"Failed to save image {i+1}: File is empty")
                            os.remove(path)  # 删除空文件
                            continue
                            
                        logger.info(f"Successfully saved image {i+1}: {path} (size: {file_size} bytes)")
                        images.append(filename)
                        
                    except Exception as e:
                        logger.error(f"Failed to save image {i+1}: {e}")
                        continue
                        
                except Exception as e:
                    logger.error(f"Failed to save image {i+1}: {e}")

            if not images:
                logger.error("No images were saved successfully")
                continue

            # 保存记录到数据库
            save_fall_record(time, user, images)

            # 发送通知
            data = {
                "record": time,
                "user": user,
                "is_clicked": 0
            }
            asyncio.run(notify_fall_event(data))
            
        except Exception as e:
            logger.error(f"Error in recorder: {e}")
            continue

def save_image(frame, filename):
    """保存图片到指定目录"""
    path = os.path.join(PICTURE_DIR, filename)
    try:
        cv2.imwrite(path, frame)
        if os.path.exists(path):
            logger.info(f"Successfully saved image: {path}")
            return path
        else:
            logger.error(f"Failed to save image: File not created")
            return None
    except Exception as e:
        logger.error(f"Failed to save image: {e}")
        return None