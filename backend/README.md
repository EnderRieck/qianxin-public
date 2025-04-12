# 牵心系统后端服务

**注：这个后端纯是cursor写的，我还没检查过**

这是牵心系统的后端服务器，使用FastAPI框架开发。

## 功能特性

- 摄像头管理和状态监控
- 摔倒记录的存储和查询
- 用户认证和授权
- RESTful API接口

## 安装和运行

1. 创建虚拟环境（推荐）：
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

2. 安装依赖：
```bash
pip install -r requirements.txt
```

3. 运行服务器：
```bash
python main.py
```

服务器将在 http://localhost:8000 运行

## API文档

启动服务器后，可以访问以下地址查看API文档：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 主要API端点

- GET /cameras/ - 获取所有摄像头列表
- GET /cameras/{camera_id} - 获取特定摄像头信息
- GET /cameras/{camera_id}/records - 获取特定摄像头的摔倒记录
- POST /cameras/{camera_id}/records - 创建新的摔倒记录

## 开发说明

- 数据库使用SQLite
- 所有API响应均为JSON格式
- 支持CORS跨域请求
- 包含基本的错误处理和验证 