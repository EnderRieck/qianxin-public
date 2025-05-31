from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base

class Camera(Base):
    __tablename__ = "cameras"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    type = Column(String)  # "indoor" 或 "outdoor"
    location = Column(JSON)  # 存储经纬度信息
    status = Column(String, default="active")

class FallRecord(Base):
    __tablename__ = "fall_records"

    id = Column(Integer, primary_key=True, index=True)
    record_time = Column(String, unique=True, index=True)  # 格式：YYYYMMDD-HH-MM-SS
    user = Column(String, index=True)
    is_clicked = Column(Boolean, default=False)
    analysis = Column(JSON, nullable=True)  # 存储AI分析结果
    images = Column(JSON)  # 存储图片路径列表
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)

class SystemLog(Base):
    __tablename__ = "system_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    module = Column(String, index=True)  # 模块名称
    level = Column(String, index=True)  # 日志级别：INFO, WARNING, ERROR, DEBUG
    message = Column(String)
    exception_details = Column(String, nullable=True)  # 异常详情 