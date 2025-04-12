from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class CameraBase(BaseModel):
    name: str
    type: str
    location: dict
    status: Optional[str] = "active"

class CameraCreate(CameraBase):
    pass

class Camera(CameraBase):
    id: int

    class Config:
        from_attributes = True

class FallRecordBase(BaseModel):
    content: str
    images: List[str]

class FallRecordCreate(FallRecordBase):
    camera_id: int
    timestamp: datetime

class FallRecord(FallRecordBase):
    id: int
    camera_id: int
    timestamp: datetime

    class Config:
        from_attributes = True

class UserBase(BaseModel):
    username: str
    email: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None 