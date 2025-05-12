import os
import time
import cv2
import glob
import logging
import queue
import threading
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import numpy as np

# 配置相对导入
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import HIK_OUTPUT_DIR, HIK_MONITOR_INTERVAL, FPS_DEFAULT

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("HikCamera")

class HikCameraSimulator:
    """
    模拟海康摄像头
    监控指定文件夹中的图片，将新图片作为视频帧输出
    """
    def __init__(self, output_dir=HIK_OUTPUT_DIR, frame_rate=FPS_DEFAULT):
        """
        初始化海康摄像头模拟器
        
        参数:
        - output_dir: 海康摄像头输出图片的文件夹
        - frame_rate: 模拟的帧率
        """
        self.output_dir = output_dir
        self.frame_rate = frame_rate
        self.running = False
        self.frame_count = 0
        self.frame_queue = queue.Queue(maxsize=100)  # 最多缓存100帧
        self.is_running = False
        self.last_frame = None  # 保存最后一帧
        self.recent_files = set()  # 记录最近处理过的文件
        self.max_recent_files = 1000  # 最多记录1000个文件
        
        # 确保输出目录存在
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 文件系统事件处理器
        self.event_handler = None
        self.observer = None
        
        # 加载现有图片
        self._load_existing_images()
        
        logger.info(f"HikCamera模拟器初始化完成, 监控目录: {self.output_dir}")
    
    def start(self):
        """启动模拟器"""
        if self.is_running:
            return
            
        self.is_running = True
        
        # 创建文件系统监控
        self.event_handler = HikImageHandler(self)
        self.observer = Observer()
        self.observer.schedule(self.event_handler, self.output_dir, recursive=False)
        self.observer.start()
        
        logger.info("HikCamera模拟器已启动")
    
    def stop(self):
        """停止模拟器"""
        if not self.is_running:
            return
            
        self.is_running = False
        
        if self.observer:
            self.observer.stop()
            self.observer.join()
            
        logger.info("HikCamera模拟器已停止")
    
    def _load_existing_images(self):
        """加载目录中已有的图片"""
        image_files = glob.glob(os.path.join(self.output_dir, "*.jpg"))
        
        # 按修改时间排序
        image_files.sort(key=lambda x: os.path.getmtime(x))
        
        logger.info(f"发现 {len(image_files)} 个现有图片文件")
        
        # 只处理最新的10张图片，避免初始化时处理过多
        for img_file in image_files[-10:]:
            self._process_image_file(img_file)
    
    def _process_image_file(self, file_path):
        """处理图片文件"""
        try:
            # 检查文件是否已处理
            if file_path in self.recent_files:
                return
                
            # 检查文件是否存在
            if not os.path.exists(file_path):
                logger.warning(f"文件不存在: {file_path}")
                return
                
            # 检查文件大小是否为0
            if os.path.getsize(file_path) == 0:
                logger.warning(f"文件大小为0: {file_path}")
                return
                
            # 等待文件写入完成（避免读取正在写入的文件）
            file_size = -1
            current_size = os.path.getsize(file_path)
            # 循环检查文件大小直到稳定（表示写入完成）
            while file_size != current_size:
                file_size = current_size
                time.sleep(0.05)  # 等待50毫秒
                try:
                    current_size = os.path.getsize(file_path)
                except:
                    break
            
            # 读取图片（使用原始文件读取而不是cv2.imread）
            try:
                with open(file_path, 'rb') as f:
                    img_data = f.read()
                    
                # 将二进制数据解码为图像
                frame = cv2.imdecode(np.frombuffer(img_data, np.uint8), cv2.IMREAD_COLOR)
                
                if frame is None:
                    logger.warning(f"无法解码图片: {file_path}")
                    return
            except Exception as e:
                logger.error(f"读取图片文件异常: {file_path}, 错误: {str(e)}")
                return
                
            # 添加到队列
            if not self.frame_queue.full():
                self.frame_queue.put(frame)
                self.last_frame = frame
                
                # 记录处理过的文件
                self.recent_files.add(file_path)
                
                # 如果记录的文件太多，移除旧的
                if len(self.recent_files) > self.max_recent_files:
                    self.recent_files.pop()
                    
                logger.info(f"处理图片: {file_path}, 当前队列大小: {self.frame_queue.qsize()}")
            else:
                logger.warning("帧队列已满，丢弃图片")
                
        except Exception as e:
            logger.error(f"处理图片异常: {file_path}, 错误: {str(e)}")
    
    def read(self):
        """
        模拟cv2.VideoCapture.read()方法，用于与现有代码兼容
        
        返回值:
        - (success, frame): 与cv2.VideoCapture.read()相同的返回格式
        """
        if not self.is_running:
            return False, None
            
        try:
            # 从队列中获取图片，最多等待1/帧率的时间
            frame = self.frame_queue.get(timeout=1.0/self.frame_rate)
            return True, frame
        except queue.Empty:
            # 如果队列为空，返回最后一帧（如果有）
            if self.last_frame is not None:
                logger.debug("队列为空，返回最后一帧")
                return True, self.last_frame
            else:
                logger.debug("队列为空，且没有最后一帧")
                return False, None
        except Exception as e:
            logger.error(f"读取帧时发生异常: {e}")
            return False, None
    
    def isOpened(self):
        """模拟cv2.VideoCapture.isOpened()方法"""
        return self.is_running
    
    def get(self, prop_id):
        """模拟cv2.VideoCapture.get()方法"""
        if prop_id == cv2.CAP_PROP_FPS:
            return self.frame_rate
        elif prop_id == cv2.CAP_PROP_FRAME_WIDTH:
            if self.last_frame is not None:
                return self.last_frame.shape[1]
            return 640  # 默认宽度
        elif prop_id == cv2.CAP_PROP_FRAME_HEIGHT:
            if self.last_frame is not None:
                return self.last_frame.shape[0]
            return 480  # 默认高度
        else:
            return 0
    
    def release(self):
        """模拟cv2.VideoCapture.release()方法"""
        self.stop()

class HikImageHandler(FileSystemEventHandler):
    """文件系统事件处理器，监控新增图片"""
    def __init__(self, camera):
        self.camera = camera
        super().__init__()
    
    def on_created(self, event):
        """当新文件创建时触发"""
        if not event.is_directory and event.src_path.lower().endswith(('.jpg', '.jpeg')):
            # 延迟一段时间再处理文件，确保文件写入完成
            # time.sleep(0.1)
            self.camera._process_image_file(event.src_path)
    
    def on_modified(self, event):
        """当文件修改时触发"""
        if not event.is_directory and event.src_path.lower().endswith(('.jpg', '.jpeg')):
            # 延迟一段时间再处理文件，确保文件写入完成
            # time.sleep(0.1)
            self.camera._process_image_file(event.src_path)

# 测试代码
if __name__ == "__main__":
    # 创建HikCamera模拟器
    camera = HikCameraSimulator()
    camera.start()
    
    try:
        # 模拟使用摄像头读取图片
        while True:
            ret, frame = camera.read()
            if ret:
                # 显示图片
                cv2.imshow("HikCamera", frame)
                
                # 按q退出
                if cv2.waitKey(100) & 0xFF == ord('q'):
                    break
            else:
                time.sleep(0.1)  # 如果没有新图片，短暂休眠
                
    except KeyboardInterrupt:
        print("程序已中断")
    finally:
        camera.release()
        cv2.destroyAllWindows()
        print("程序已退出") 