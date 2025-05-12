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
import glob
from datetime import datetime, timedelta
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import HIK_OUTPUT_DIR, HIK_MONITOR_INTERVAL, FPS_DEFAULT

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("HikCameraSimulator")

class HikCameraGenerator:
    """海康摄像头图片生成器"""
    
    def __init__(self, output_dir=HIK_OUTPUT_DIR, source=0, interval=0.5, max_files=100):
        """
        初始化海康摄像头图片生成器
        
        参数:
        - output_dir: 输出目录
        - source: 视频源（摄像头ID或视频文件路径）
        - interval: 图片生成间隔（秒）
        - max_files: 最大保留文件数
        """
        self.output_dir = output_dir
        self.source = source
        self.interval = interval
        self.max_files = max_files
        self.is_running = False
        
        # 确保输出目录存在
        os.makedirs(self.output_dir, exist_ok=True)
        
        logger.info(f"海康摄像头图片生成器初始化完成, 输出目录: {self.output_dir}")
    
    def cleanup_old_files(self):
        """清理旧文件，保持目录中文件数量不超过max_files"""
        try:
            # 获取所有jpg文件
            files = glob.glob(os.path.join(self.output_dir, "*.jpg"))
            if len(files) > self.max_files:
                # 按修改时间排序
                files.sort(key=os.path.getmtime)
                # 删除最旧的文件
                for file in files[:-self.max_files]:
                    os.remove(file)
                    logger.debug(f"删除旧文件: {file}")
        except Exception as e:
            logger.error(f"清理文件时发生错误: {e}")
    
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
        last_cleanup_time = time.time()
        
        try:
            while self.is_running:
                # 定期清理旧文件（每30秒清理一次）
                current_time = time.time()
                if current_time - last_cleanup_time > 30:
                    self.cleanup_old_files()
                    last_cleanup_time = current_time
                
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
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"hik_{timestamp}.jpg"
                filepath = os.path.join(self.output_dir, filename)
                
                # 保存图片
                cv2.imwrite(filepath, frame)
                logger.debug(f"生成图片: {filename}")
                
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
    parser.add_argument("--interval", type=float, default=0.5, help="图片生成间隔（秒）")
    parser.add_argument("--output", type=str, default=HIK_OUTPUT_DIR, help="输出目录")
    parser.add_argument("--max-files", type=int, default=100, help="最大保留文件数")
    args = parser.parse_args()
    
    # 将source转换为摄像头ID或视频文件路径
    try:
        source = int(args.source)
    except ValueError:
        # 处理视频文件路径
        source = args.source
        # 如果是相对路径，转换为绝对路径
        if not os.path.isabs(source):
            source = os.path.join(os.path.dirname(os.path.dirname(__file__)), source.lstrip('/\\'))
        # 确保路径存在
        if not os.path.exists(source):
            logger.error(f"视频文件不存在: {source}")
            return
    
    # 创建生成器并启动
    generator = HikCameraGenerator(
        output_dir=args.output,
        source=source,
        interval=args.interval,
        max_files=args.max_files
    )
    
    try:
        generator.start()
    except KeyboardInterrupt:
        logger.info("接收到用户中断信号")
    finally:
        generator.stop()

if __name__ == "__main__":
    main() 