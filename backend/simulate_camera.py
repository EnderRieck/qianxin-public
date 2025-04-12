"""
模拟生成海康摄像头的图片
将图片保存到指定目录，供海康摄像头模拟器读取
**测试使用，实际部署时无意义**
"""

import os
import time
import cv2
import numpy as np
import logging
import argparse
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import HIK_OUTPUT_DIR, HIK_MONITOR_INTERVAL, FPS_DEFAULT
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("HikCameraSimulator")

class HikCameraGenerator:
    """海康摄像头图片生成器"""
    
    def __init__(self, output_dir=HIK_OUTPUT_DIR, source=0, interval=0.1):
        """
        初始化海康摄像头图片生成器
        
        参数:
        - output_dir: 输出目录
        - source: 视频源（摄像头ID或视频文件路径）
        - interval: 图片生成间隔（秒）
        """
        self.output_dir = output_dir
        self.source = source
        self.interval = interval
        self.is_running = False
        
        # 确保输出目录存在
        os.makedirs(self.output_dir, exist_ok=True)
        
        logger.info(f"海康摄像头图片生成器初始化完成, 输出目录: {self.output_dir}")
    
    def start(self):
        """启动图片生成器"""
        if self.is_running:
            logger.warning("图片生成器已在运行中")
            return
        
        self.is_running = True
        logger.info(f"开始生成图片，间隔: {self.interval}秒")
        
        # 创建视频捕获对象
        cap = cv2.VideoCapture(self.source)
        if not cap.isOpened():
            logger.error(f"无法打开视频源: {self.source}")
            self.is_running = False
            return
        
        frame_count = 0
        
        try:
            while self.is_running:
                # 读取一帧
                ret, frame = cap.read()
                if not ret:
                    # 如果是视频文件，则循环播放
                    if isinstance(self.source, str) and os.path.isfile(self.source):
                        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                        continue
                    else:
                        logger.error("无法读取帧")
                        break
                
                # 生成文件名（使用时间戳和帧计数）
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                filename = f"hik_frame_{timestamp}_{frame_count:06d}.jpg"
                filepath = os.path.join(self.output_dir, filename)
                
                # 保存图片
                cv2.imwrite(filepath, frame)
                logger.info(f"生成图片: {filename}")
                
                # 显示图片
                cv2.imshow("HikCamera Generator", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                
                frame_count += 1
                time.sleep(self.interval)
        
        except KeyboardInterrupt:
            logger.info("接收到用户中断信号")
        except Exception as e:
            logger.error(f"生成图片时发生异常: {e}")
        finally:
            cap.release()
            cv2.destroyAllWindows()
            self.is_running = False
            logger.info("图片生成器已停止")
    
    def stop(self):
        """停止图片生成器"""
        if not self.is_running:
            logger.warning("图片生成器未运行")
            return
        
        self.is_running = False
        logger.info("正在停止图片生成器...")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="海康摄像头图片生成器")
    parser.add_argument("--source", type=str, default="0", help="视频源（摄像头ID或视频文件路径）")
    parser.add_argument("--interval", type=float, default=0.1, help="图片生成间隔（秒）")
    parser.add_argument("--output", type=str, default=HIK_OUTPUT_DIR, help="输出目录")
    args = parser.parse_args()
    
    # 将source转换为摄像头ID或视频文件路径
    try:
        source = int(args.source)
    except ValueError:
        source = args.source
    
    # 创建生成器并启动
    generator = HikCameraGenerator(
        output_dir=args.output,
        source=source,
        interval=args.interval
    )
    
    try:
        generator.start()
    except KeyboardInterrupt:
        logger.info("接收到用户中断信号")
    finally:
        generator.stop()

if __name__ == "__main__":
    main() 