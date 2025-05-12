from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from multiprocessing import Process, Queue, freeze_support
import uvicorn
from typing import List, Optional, Dict, Set
from pydantic import BaseModel
from datetime import datetime
import json
import os
import logging
import asyncio
import time
import base64

from schemas import Camera, FallRecord
from database import get_db
from config import CAMERA_ON, RECORDER_ON, FALL_RECORD_FILE, PICTURE_DIR
from llm import doubao_vision_no_stream
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="牵心系统后端API")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置具体的源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 创建全局队列用于进程间通信
frame_queue = None
record_queue = None

def init_queues():
    global frame_queue, record_queue
    frame_queue = Queue()
    record_queue = Queue()

def examiner_process(frame_queue, record_queue):
    from examiner import examiner
    examiner(frame_queue, record_queue)

def recorder_process(record_queue):
    from recorder import recorder
    recorder(record_queue)

def start_detection():
    """在单独的进程中启动检测服务"""
    if CAMERA_ON:
        p1 = Process(target=examiner_process, args=(frame_queue, record_queue))
        p1.start()

    if RECORDER_ON:
        p2 = Process(target=recorder_process, args=(record_queue,))
        p2.start()

# 添加事件广播管理
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except WebSocketDisconnect:
                await self.disconnect(connection)

manager = ConnectionManager()

# 修改WebSocket连接处理
@app.websocket("/ws/camera/{camera_id}")
async def websocket_endpoint(websocket: WebSocket, camera_id: int):
    await websocket.accept()
    ping_interval = 30  # 30秒发送一次ping
    last_ping = time.time()
    
    try:
        while True:
            try:
                # 定期发送ping保持连接
                current_time = time.time()
                if current_time - last_ping >= ping_interval:
                    await websocket.send_text("ping")
                    last_ping = current_time

                if frame_queue:
                    try:
                        frame = frame_queue.get_nowait()  # 非阻塞获取
                        await websocket.send_bytes(frame)
                        await asyncio.sleep(0.03)  # 限制帧率约30fps
                    except asyncio.QueueEmpty:
                        await asyncio.sleep(0.01)
                else:
                    await asyncio.sleep(0.01)
            except WebSocketDisconnect:
                break
            except Exception as e:
                # logging.error(f"Frame sending error: {e}")
                await asyncio.sleep(0.1)
                continue
                
    except Exception as e:
        logging.error(f"WebSocket error: {e}")
    finally:
        logging.info(f"WebSocket connection closed for camera {camera_id}")

@app.websocket("/ws/notifications")
async def notification_endpoint(websocket: WebSocket):
    try:
        await manager.connect(websocket)
        while True:
            try:
                # 保持连接活跃
                await websocket.receive_text()
            except WebSocketDisconnect:
                break
    finally:
        manager.disconnect(websocket)

# 添加内部API用于接收摔倒事件
@app.post("/internal/fall-event")
async def receive_fall_event(req: Request):
    data = await req.json()
    message = {
        "type": "fall_detected",
        "data": {
            "timestamp": data["event"]["record"],
            "camera_id": 0,
            "content": "检测到摔倒事件"
        }
    }
    await manager.broadcast(message)

    
    return {"status": "success"}

# 数据模型
class Camera(BaseModel):
    id: int
    name: str
    type: str  # "indoor" 或 "outdoor"
    location: dict  # {"lat": float, "lng": float}
    status: str = "active"

class FallRecord(BaseModel):
    id: int
    camera_id: int
    timestamp: datetime
    content: str
    images: List[str]

# 模拟数据
cameras = {}
fall_records = []

# 从前端代码中导入的摄像头位置数据
indoor_camera_positions = [
    {"lat": 0.766707258962197, "lng": 0.37845643549475844},
    {"lat": 0.7523033687294405, "lng": 0.38624328850767053},
    # ... 其他位置数据
]

# 初始化摄像头数据
for idx, pos in enumerate(indoor_camera_positions):
    camera = Camera(
        id=idx,
        name=f"室内摄像头{idx}",
        type="indoor",
        location=pos
    )
    cameras[idx] = camera

# API路由
@app.get("/")
async def root():
    return {"message": "欢迎使用牵心系统API"}

@app.get("/cameras/", response_model=List[Camera])
async def get_cameras(type: Optional[str] = None):
    if type:
        return [cam for cam in cameras.values() if cam.type == type]
    return list(cameras.values())

@app.get("/cameras/{camera_id}", response_model=Camera)
async def get_camera(camera_id: int):
    if camera_id not in cameras:
        raise HTTPException(status_code=404, detail="摄像头未找到")
    return cameras[camera_id]

@app.get("/cameras/{camera_id}/records", response_model=List[FallRecord])
async def get_camera_records(camera_id: int):
    if camera_id not in cameras:
        raise HTTPException(status_code=404, detail="摄像头未找到")
    return [record for record in fall_records if record.camera_id == camera_id]

@app.post("/cameras/{camera_id}/records", response_model=FallRecord)
async def create_fall_record(camera_id: int, record: FallRecord):
    if camera_id not in cameras:
        raise HTTPException(status_code=404, detail="摄像头未找到")
    fall_records.append(record)
    return record

@app.get("/cameras/{camera_id}/fall-records")
async def get_fall_records(camera_id: int):
    try:
        file_path = os.path.join(os.path.dirname(__file__), "fall_record.json")
        with open(file_path, "r", encoding='utf-8') as f:
            records = json.load(f)
            formatted_records = []
            for record in records:
                # 改进格式化记录
                formatted_record = {
                    "id": record["record"],
                    "content": "检测到摔倒事件",
                    "timestamp": record["record"],
                    "images": [
                        f"{record['user']}-{record['record']}-001.jpg",
                        f"{record['user']}-{record['record']}-002.jpg",
                        f"{record['user']}-{record['record']}-003.jpg"
                    ]
                }
                logging.info(f"Processing record: {formatted_record}")
                formatted_records.append(formatted_record)
            return formatted_records
    except FileNotFoundError as e:
        logging.error(f"File not found: {str(e)}")
        return []
    except json.JSONDecodeError as e:
        logging.error(f"JSON decode error: {str(e)}")
        return []
    except Exception as e:
        logging.error(f"Unexpected error: {str(e)}")
        return []

@app.get("/cameras/0/fall-records/analysis/{record_id}")
async def get_fall_record_analysis(record_id: str):
    with open(FALL_RECORD_FILE, "r+") as f:
        records = json.load(f)
        record_index = -1
        for i in range(len(records)):
            if records[i]["record"] == record_id:
                record_index = i
                break
        if record_index == -1:
            raise HTTPException(status_code=404, detail="Record not found")
        analysis = None
        if "analysis" not in records[record_index]:
            user = records[record_index]["user"]
            analyse_system_prompt = """
                # 角色
                牵心系统的物业管理人员端智能助手

                # 背景
                牵心是一个面向社区的AI原生适老化平台，致力于解决摔倒检测、老年人活跃度评估等老年社区核心痛点，以自研创新算法和大模型技术为依托，利用多智能体协作的模式，为空巢独居老人家属、养老院管理人员、物业管理人员等多类用户群体提供针对性的服务。

                # 职责
                - 对于检测到摔倒的在时间上连续的几张图片，分析其摔倒状况、严重程度、可能受伤部位以及援救时应注意什么，标注可能的伤害链（如：手腕着地→可能桡骨骨折→需避免牵拉）
                - 回答用户的问题
                - 提供帮助和指导
                - 解决用户的问题

                # 语言风格
                - 专业细心，有耐心
                
                # 输出格式
                - 输出为json格式，包含以下字段：
                    - confidence: 摔倒可能性
                    - fall_type: 摔倒类型
                    - conclusion: 结论
                    - suggestions: 建议
                - 示例：
                    {
                        "confidence": 0.85,
                        "fall_type": "侧向摔倒",
                        "conclusion": "检测到业主发生侧向摔倒，摔倒可能性较高。可能发生手腕着地→可能桡骨骨折→需避免牵拉。",
                        "suggestions": ["立即前往现场查看业主状况", "救援过程中避免手腕处牵拉", "如有必要，拨打120急救电话"]
                    }

                # 要求
                - 所有医疗建议必须标注"需经专业医护人员确认"免责声明
                - 遇到疑似骨折等情况时，必须强调"切勿移动伤者"等关键警示
            """

            images= [
                f"{PICTURE_DIR}/{user}-{record_id}-001.jpg",
                f"{PICTURE_DIR}/{user}-{record_id}-002.jpg",
                f"{PICTURE_DIR}/{user}-{record_id}-003.jpg"
            ]
            
            image_b64s = []
            for image in images:
                with open(image, "rb") as image_file:
                    image_b64s.append("data:image/jpeg;base64," + base64.b64encode(image_file.read()).decode('utf-8'))
            
            
            messages = [
                {"role": "system", "content": analyse_system_prompt},
                {"role": "user", "content": [
                    {"type": "text", "text": f"分析以下图片, 摔倒时间为{record_id}"},
                    {"type": "image_url", "image_url": {"url": image_b64s[0]}},
                    {"type": "image_url", "image_url": {"url": image_b64s[1]}},
                    {"type": "image_url", "image_url": {"url": image_b64s[2]}}
                    ]
                }
            ]
            
            analysis = doubao_vision_no_stream(messages)
            try:
                analysis = json.loads(analysis)
            except Exception as e:
                logging.error(f"JSON decode error: {str(e)}")
                raise HTTPException(status_code=500, detail="JSON decode error")
            
            records[record_index]["analysis"] = analysis
            with open(FALL_RECORD_FILE, "w") as f:
                json.dump(records, f, indent=4)

        else:
            analysis = records[record_index]["analysis"]
        
        return analysis

@app.post("/fall-records/{record_id}/update")
async def update_fall_record(record_id: str):
    with open(FALL_RECORD_FILE, "r+") as f:
        records = json.load(f)
        for record in records:
            if record["record"] == record_id:
                record["is_clicked"] = 1
                f.seek(0)
                json.dump(records, f, indent=4)
                return {"status": "success"}
    raise HTTPException(status_code=404, detail="Record not found")

def save_fall_record(user: str, record_id: str, images: List[str]):
    """保存摔倒记录"""
    record = {
        "user": user,
        "record_id": record_id,
        "timestamp": datetime.now().isoformat(),
        "images": images
    }
    
    # 确保图片文件存在
    for image in images:
        if not os.path.exists(image):
            raise FileNotFoundError(f"Image file not found: {image}")
    
    # 读取现有记录
    if os.path.exists(FALL_RECORD_FILE):
        with open(FALL_RECORD_FILE, 'r', encoding='utf-8') as f:
            records = json.load(f)
    else:
        records = []
    
    # 添加新记录
    records.append(record)
    
    # 保存记录
    with open(FALL_RECORD_FILE, 'w', encoding='utf-8') as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

@app.get("/images/{filename}")
async def get_image(filename: str):
    file_path = os.path.join(PICTURE_DIR, filename)
    # 安全检查：确保文件路径在允许的目录内
    if not os.path.abspath(file_path).startswith(os.path.abspath(PICTURE_DIR)):
        raise HTTPException(status_code=400, detail="Invalid file path")
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(file_path)

def main():
    init_queues()
    start_detection()
    uvicorn.run(app, host="0.0.0.0", port=8000)

if __name__ == "__main__":
    freeze_support()
    main()