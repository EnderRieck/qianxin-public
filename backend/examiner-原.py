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

def detect_fall(head, foot, hf_distance, last_fall_moment):
    """检测摔倒"""
    current_time = time.time()
    if current_time - last_fall_moment <= INTERVAL:
        return False, ""
    
    # 头部运动距离
    if head[0] is not None and head[-1] is not None:
        move_distance = y_dis(head[0], head[-1])
    else:
        move_distance = 0

    is_falling = (
        (move_distance >= RELATIVE_DISTANCE * hf_distance and hf_distance != 0)
    )
    
    if is_falling:
        logging.warning("DETECTED FALLING!!!!!")
        
        record = time.strftime("%Y%m%d-%H-%M-%S", time.localtime(current_time))
        return True, record
    
    return False, ""

def record_fall_frames(record_time, user, frames, fps):
    """记录摔倒相关帧"""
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
            else:
                # 创建一个黑色的空白帧
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        logging.info(f"保存第{i+1}个摔倒帧 (索引: {idx})")
        result_frames.append(frame)
    
    return [
        record_time,
        user,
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

    is_recording = False  # 是否正在记录摔倒

    # 摔倒的格式化时间，用于添加记录
    record = ""
    fall_record = []
    
    head = []
    foot = []
    frames = []
    
    hf_distance = 0
    last_fall_moment = 0

    # 遍历视频帧
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            if USE_VIDEO and not HIK_CAMERA_ENABLED:
                loop_video()
                continue
            else:
                # logging.info("等待新帧...")
                # time.sleep(0.1)  # 短暂休眠，避免CPU占用过高
                continue  # 对于hikCamera，继续尝试获取新帧

        frames.append(frame)
        if len(frames) > int(fps):
            del frames[0]

        results = model.track(frame)
        
        # 先显示图像
        if len(results) > 0:
            annotated_frame = results[0].plot()
        else:
            annotated_frame = frame
        cv2.imshow("YOLO推理", annotated_frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

        # 记录头部和脚部位置，无检测时标记为 None
        if not validate_results(results):
            head.append(None)
            foot.append(None)
        else:
            xy = results[0].keypoints.xy
            kpts = xy[0].cpu().numpy()
            
            head_position = [int(kpts[0][0]), int(kpts[0][1])]
            if head_position[0] == 0 and head_position[1] == 0:
                head.append(None)
            else:
                head.append(head_position)
            
            foot_position1 = [int(kpts[15][0]), int(kpts[15][1])]
            foot_position2 = [int(kpts[16][0]), int(kpts[16][1])]
            
            if ((foot_position1[0] == 0 and foot_position1[1] == 0) or 
                (foot_position2[0] == 0 and foot_position2[1] == 0)):
                foot.append(None)
            else:
                # 如果两个脚部位置都有效，选择距离头部最远的
                foot.append(max(foot_position1, foot_position2, 
                              key=lambda x: distance(x, head_position)))
         
        
        if len(head) > fps:
            del head[0]
            del foot[0]

        if is_recording == True and time.time()-last_fall_moment >= 0.5:
            is_recording = False
            fall_record.append(frame)
            rqueue.put(fall_record)
            logging.info("Finish Record")
            logging.info(f"Queue size now is: {rqueue.qsize()}")
            fall_record = []

        # 检测是否摔倒
        is_fall, record = detect_fall(head, foot, hf_distance, last_fall_moment)
        if is_fall:
            last_fall_moment = time.time()
            logging.info(record)
            is_recording = True
            
            # 记录摔倒前1、0.5秒以及摔倒时刻的图片
            fall_record = record_fall_frames(record, USER, frames, fps)
            logging.info("Start Record")
            head = []
            foot = []
        else:
            # 更新头脚间距 hf_distance，仅在当前帧检测到头部和脚部时更新
            if head[-1] is not None and foot[-1] is not None:
                if len(head) == 1 or hf_distance == 0:
                    hf_distance = distance(head[-1], foot[-1])
                else:
                    hf_distance = (hf_distance + distance(head[-1], foot[-1])) / 2
            else :
                hf_distance = 0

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