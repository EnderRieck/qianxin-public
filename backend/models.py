from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, DateTime, JSON
from sqlalchemy.orm import relationship

from .database import Base

class Camera(Base):
    __tablename__ = "cameras"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    type = Column(String)  # "indoor" 或 "outdoor"
    location = Column(JSON)  # 存储经纬度信息
    status = Column(String, default="active")

    records = relationship("FallRecord", back_populates="camera")

class FallRecord(Base):
    __tablename__ = "fall_records"

    id = Column(Integer, primary_key=True, index=True)
    camera_id = Column(Integer, ForeignKey("cameras.id"))
    timestamp = Column(DateTime)
    content = Column(String)
    images = Column(JSON)  # 存储图片URL列表

    camera = relationship("Camera", back_populates="records")

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True) 