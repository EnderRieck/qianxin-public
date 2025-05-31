import cv2
import time
import math
from ultralytics import YOLO
from ultralytics.nn.tasks import PoseModel

import logging
import sys
import os
import numpy as np
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import CAMERA, VIRTUAL, USER, INTERVAL, RELATIVE_DISTANCE, FPS_DEFAULT, USE_VIDEO, TEST_VIDEO, HIK_CAMERA_ENABLED

# 如果启用了海康摄像头，导入对应的模块
if HIK_CAMERA_ENABLED:
    from hik_camera import HikCameraSimulator

# 修改日志配置
logging.basicConfig(
    level=logging.WARNING,  # 改为WARNING级别
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# 禁用YOLO的详细输出
logging.getLogger('ultralytics').setLevel(logging.CRITICAL)

# 设置模型
model = YOLO('yolo11n-pose.pt')
model.verbose = False  # 添加这行来禁用详细输出

def distance(a, b):
    """计算两点之间的欧几里得距离"""
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)

def y_dis(a,b):
    if a[1] > b[1]:
        return 0
    return abs(a[1] - b[1])

def validate_results(results):
    """验证YOLO的输出是否有效"""
    if len(results) == 0:
        return False
    
    if not hasattr(results[0], "keypoints") or results[0].keypoints is None:
        return False
    
    xy = results[0].keypoints.xy
    if xy is None or xy.shape[0] == 0:
        return False
    
    kpts = xy[0].cpu().numpy()
    if kpts.shape[0] < 17:
        return False
    
    return True

class PersonTracker:
    def __init__(self, person_id):
        self.person_id = person_id
        self.head = []
        self.foot = []
        self.hf_distance = 0
        self.last_fall_moment = 0
        self.is_recording = False
        self.fall_record = []

    def update_positions(self, head_pos, foot_pos):
        self.head.append(head_pos)
        self.foot.append(foot_pos)
        if len(self.head) > FPS_DEFAULT:
            del self.head[0]
            del self.foot[0]

    def detect_fall(self):
        """检测摔倒"""
        current_time = time.time()
        if current_time - self.last_fall_moment <= INTERVAL:
            return False, ""
        
        # 头部运动距离
        if self.head[0] is not None and self.head[-1] is not None:
            move_distance = y_dis(self.head[0], self.head[-1])
        else:
            move_distance = 0

        is_falling = (
            (move_distance >= RELATIVE_DISTANCE * self.hf_distance and self.hf_distance != 0)
        )
        
        if is_falling:
            logging.warning(f"DETECTED FALLING for person {self.person_id}!!!!!")
            record = time.strftime("%Y%m%d-%H-%M-%S", time.localtime(current_time))
            return True, record
        
        return False, ""

    def update_hf_distance(self):
        """更新头脚间距"""
        if self.head[-1] is not None and self.foot[-1] is not None:
            if len(self.head) == 1 or self.hf_distance == 0:
                self.hf_distance = distance(self.head[-1], self.foot[-1])
            else:
                self.hf_distance = (self.hf_distance + distance(self.head[-1], self.foot[-1])) / 2
        else:
            self.hf_distance = 0

def record_fall_frames(record_time, user, frames, fps, person_id):
    """记录摔倒相关帧"""
    logging.info(f"Recording fall frames: time={record_time}, user={user}, fps={fps}, person_id={person_id}")
    logging.info(f"Total frames available: {len(frames)}")
    
    # 检查frames列表是否有足够的长度
    if len(frames) < fps:
        logging.warning(f"帧数据不足: 只有{len(frames)}帧, 需要{fps}帧")
        # 如果帧数不足，则复制最后一帧以补充
        while len(frames) < fps:
            frames.append(frames[-1] if frames else None)
    
    # 确保要保存的三帧都有效
    frame_indices = [0, fps//2, -1]  # 摔倒前1秒, 摔倒前0.5秒, 摔倒时刻
    result_frames = []
    
    for i, idx in enumerate(frame_indices):
        frame = frames[idx]
        if frame is None:
            logging.error(f"第{i+1}个帧数据为空 (索引: {idx})")
            # 使用上一个有效帧或创建空白帧
            if result_frames:
                frame = result_frames[-1]
                logging.info(f"使用上一个有效帧作为第{i+1}帧")
            else:
                # 创建一个黑色的空白帧
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
                logging.info(f"创建空白帧作为第{i+1}帧")
        
        # 检查帧数据
        if not isinstance(frame, np.ndarray):
            logging.error(f"第{i+1}帧数据类型无效: {type(frame)}")
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            logging.info(f"创建空白帧替换无效的第{i+1}帧")
        
        if frame.size == 0:
            logging.error(f"第{i+1}帧数据为空")
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            logging.info(f"创建空白帧替换空的第{i+1}帧")
        
        height, width = frame.shape[:2]
        if height == 0 or width == 0:
            logging.error(f"第{i+1}帧尺寸无效: {width}x{height}")
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            logging.info(f"创建空白帧替换尺寸无效的第{i+1}帧")
        
        logging.info(f"保存第{i+1}个摔倒帧 (索引: {idx}, 尺寸: {width}x{height})")
        result_frames.append(frame)
    
    # 检查结果帧
    if len(result_frames) != 3:
        logging.error(f"结果帧数量不正确: {len(result_frames)}")
        return None
    
    logging.info("成功生成所有摔倒帧")
    return [
        record_time,
        f"{user}_{person_id}",  # 添加person_id以区分不同人
        result_frames[0],  # 摔倒前1秒
        result_frames[1],  # 摔倒前0.5秒
        result_frames[2]   # 摔倒时刻
    ]

def get_camera():
    """根据配置获取适当的摄像头"""
    if HIK_CAMERA_ENABLED:
        logging.info("使用HikCamera模拟摄像头")
        cap = HikCameraSimulator()
        cap.start()
        return cap
    elif USE_VIDEO:
        logging.info(f"使用测试视频: {TEST_VIDEO}")
        return cv2.VideoCapture(TEST_VIDEO)
    else:
        logging.info(f"使用系统摄像头ID: {CAMERA}")
        return cv2.VideoCapture(CAMERA)

def examiner(fqueue, rqueue):
    """视频帧处理函数"""
    # 获取摄像头
    cap = get_camera()
    
    # 设置视频循环播放
    if USE_VIDEO and not HIK_CAMERA_ENABLED:
        def loop_video():
            if cap.get(cv2.CAP_PROP_POS_FRAMES) == cap.get(cv2.CAP_PROP_FRAME_COUNT):
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    
    fps = int(cap.get(cv2.CAP_PROP_FPS))  # 获取摄像头的帧率
    if VIRTUAL == 1:
        fps = FPS_DEFAULT

    logging.info(f"FPS now is: {fps}")

    # 用于跟踪每个人的状态
    person_trackers = {}
    frames = []

    # 遍历视频帧
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            if USE_VIDEO and not HIK_CAMERA_ENABLED:
                loop_video()
                continue
            else:
                continue  # 对于hikCamera，继续尝试获取新帧

        frames.append(frame)
        if len(frames) > int(fps):
            del frames[0]

        results = model.track(frame, persist=True)
        
        # 先显示图像
        if len(results) > 0:
            annotated_frame = results[0].plot()
        else:
            annotated_frame = frame
        cv2.imshow("YOLO推理", annotated_frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

        if len(results) > 0 and hasattr(results[0], "boxes") and results[0].boxes is not None:
            # 获取所有检测到的人的ID
            current_ids = results[0].boxes.id.cpu().numpy().astype(int) if results[0].boxes.id is not None else []
            
            # 更新每个人的状态
            for i, person_id in enumerate(current_ids):
                if person_id not in person_trackers:
                    person_trackers[person_id] = PersonTracker(person_id)
                
                tracker = person_trackers[person_id]
                
                # 获取关键点
                if hasattr(results[0], "keypoints") and results[0].keypoints is not None:
                    kpts = results[0].keypoints.xy[i].cpu().numpy()
                    
                    # 获取头部位置
                    head_position = [int(kpts[0][0]), int(kpts[0][1])]
                    if head_position[0] == 0 and head_position[1] == 0:
                        head_position = None
                    
                    # 获取脚部位置
                    foot_position1 = [int(kpts[15][0]), int(kpts[15][1])]
                    foot_position2 = [int(kpts[16][0]), int(kpts[16][1])]
                    
                    if ((foot_position1[0] == 0 and foot_position1[1] == 0) or 
                        (foot_position2[0] == 0 and foot_position2[1] == 0)):
                        foot_position = None
                    else:
                        # 如果两个脚部位置都有效，选择距离头部最远的
                        foot_position = max(foot_position1, foot_position2, 
                                         key=lambda x: distance(x, head_position) if head_position is not None else 0)
                    
                    tracker.update_positions(head_position, foot_position)
                    tracker.update_hf_distance()
                    
                    # 检测摔倒
                    is_fall, record = tracker.detect_fall()
                    if is_fall:
                        tracker.last_fall_moment = time.time()
                        logging.info(f"Fall detected for person {person_id}: {record}")
                        tracker.is_recording = True
                        tracker.fall_record = record_fall_frames(record, USER, frames, fps, person_id)
                        logging.info("Start Record")
                        tracker.head = []
                        tracker.foot = []
                    
                    # 处理记录
                    if tracker.is_recording and time.time() - tracker.last_fall_moment >= 0.5:
                        tracker.is_recording = False
                        rqueue.put(tracker.fall_record)
                        logging.info(f"Finish Record for person {person_id}")
                        logging.info(f"Queue size now is: {rqueue.qsize()}")
                        tracker.fall_record = []

        # 将帧转换为JPEG格式的二进制编码
        _, jpg_buffer = cv2.imencode('.jpg', frame)
        frame_data = jpg_buffer.tobytes()
        if fqueue.qsize() > 5:
            fqueue.get()
            fqueue.put(frame_data)
        else:
            fqueue.put(frame_data)

    # 释放视频捕获对象并关闭显示窗口
    cap.release()
    cv2.destroyAllWindows()