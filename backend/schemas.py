from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime

class Camera(BaseModel):
    id: int
    name: str
    type: str  # "indoor" 或 "outdoor"
    location: Dict[str, float]  # {"lat": float, "lng": float}
    status: str = "active"

class FallRecord(BaseModel):
    id: Optional[int] = None
    record_time: str  # 格式：YYYYMMDD-HH-MM-SS
    user: str
    is_clicked: bool = False
    analysis: Optional[Dict] = None
    images: List[str]
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class User(BaseModel):
    id: Optional[int] = None
    username: str
    email: str
    hashed_password: str
    is_active: bool = True

    class Config:
        from_attributes = True

# 从前端代码中导入的摄像头位置数据
indoor_camera_positions = [
    {"lat": 0.766707258962197, "lng": 0.37845643549475844},
    {"lat": 0.7523033687294405, "lng": 0.38624328850767053},
]

# 初始化摄像头数据
cameras = {}
for idx, pos in enumerate(indoor_camera_positions):
    camera = Camera(
        id=idx,
        name=f"室内摄像头{idx}",
        type="indoor",
        location=pos
    )
    cameras[idx] = camera

class CameraBase(BaseModel):
    name: str
    type: str
    location: dict
    status: Optional[str] = "active"

class CameraCreate(CameraBase):
    pass

class UserBase(BaseModel):
    username: str
    email: str

class UserCreate(UserBase):
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None 