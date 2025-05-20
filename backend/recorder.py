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

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import PICTURE_DIR

async def notify_fall_event(record_data):
    async with httpx.AsyncClient() as client:
        try:
            await client.post(
                'http://127.0.0.1:8000/internal/fall-event',
                json={"event": record_data},
                timeout=5.0
            )
        except Exception as e:
            logging.error(f"Failed to notify fall event: {e}")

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
    except Exception as e:
        logging.error(f"Failed to save fall record: {e}")
        db.rollback()
    finally:
        db.close()

def recorder(rqueue):
    while True:
        try:
            record = rqueue.get()
            if not record:
                continue

            time = record[0]
            user = record[1]
            images = []
            
            # 保存图片
            for i in range(3):
                try:
                    filename = f"{user}-{time}-{(i+1):03d}.jpg"
                    path = os.path.join(PICTURE_DIR, filename)
                    img = record[i+2]
                    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                    Image.fromarray(img_rgb).save(path)
                    images.append(filename)
                except Exception as e:
                    logging.error(f"Failed to save image {i}: {e}")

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
            logging.error(f"Error in recorder: {e}")
            continue

def save_image(frame, filename):
    """保存图片到指定目录"""
    path = os.path.join(PICTURE_DIR, filename)
    cv2.imwrite(path, frame)
    return path