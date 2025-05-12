import cv2
import json
import os
import logging
import asyncio
import httpx
import sys
import os
from PIL import Image

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import PICTURE_DIR, FALL_RECORD_FILE

async def notify_fall_event(record_data):
    async with httpx.AsyncClient() as client:
        try:
            await client.post(
                'http://127.0.0.1:8000/internal/fall-event',
                json={"event": record_data},
                timeout=5.0  # 添加超时
            )
        except Exception as e:
            logging.error(f"Failed to notify fall event: {e}")

def recorder(rqueue):
    while True:
        try:
            record = rqueue.get()
            if not record:
                continue

            time = record[0]
            user = record[1]
            
            # 保存图片
            for i in range(3):  # 修改为3张图片
                try:
                    filename = f"{user}-{time}-{(i+1):03d}.jpg"
                    path = os.path.join(PICTURE_DIR, filename)
                    img = record[i+2]
                    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)  # 转换为 RGB
                    Image.fromarray(img_rgb).save(path)
                except Exception as e:
                    logging.error(f"Failed to save image {i}: {e}")

            data = {
                "record": time,
                "user": user,
                "is_clicked": 0
            }

            # 更新记录文件
            try:
                with open(FALL_RECORD_FILE, "r+") as f:
                    try:
                        rdata = json.load(f)
                    except json.JSONDecodeError:
                        rdata = []
                    rdata.insert(0, data)
                    f.seek(0)
                    f.truncate()
                    json.dump(rdata, f, indent=4)
            except Exception as e:
                logging.error(f"Failed to update record file: {e}")

            # 发送通知
            asyncio.run(notify_fall_event(data))
            
        except Exception as e:
            logging.error(f"Error in recorder: {e}")
            continue

def save_image(frame, filename):
    """保存图片到指定目录"""
    path = os.path.join(PICTURE_DIR, filename)
    cv2.imwrite(path, frame)
    return path