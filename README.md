# 小区监控系统

本系统用于实现小区内的人员监控和摔倒检测功能。

## 功能特性

- 实时视频监控
- 基于YOLO的人体姿态检测
- 摔倒事件自动识别与记录
- 支持多种摄像头接入方式
- WebSocket实时通知
- 支持海康摄像头模拟器

## 安装依赖

```bash
pip install -r requirements.txt
```

## 配置

修改`backend/config.py`文件以配置系统参数：

1. 摄像头配置
2. 摔倒检测参数
3. 海康摄像头模拟器配置
4. 系统服务配置

## 运行

### 启动后端服务

```bash
cd backend
python app.py
```

### 启动前端服务

```bash
cd frontend
npm install
npm run dev
```

## 海康摄像头模拟器

系统集成了海康摄像头模拟器，可以模拟海康摄像头的行为，便于开发和测试。

### 使用摄像头模拟器

1. 在`config.py`中设置`HIK_CAMERA_ENABLED = True`
2. 确保输出目录存在（默认为`backend/hik_output`）
3. 启动系统

### 生成模拟图片

使用`simulate_camera.py`脚本生成模拟图片：

```bash
# 使用系统摄像头作为视频源
python backend/simulate_camera.py

# 使用视频文件作为视频源
python backend/simulate_camera.py --source path/to/video.mp4

# 自定义图片生成间隔（秒）
python backend/simulate_camera.py --interval 0.5

# 自定义输出目录
python backend/simulate_camera.py --output path/to/output
```

### 如何工作

1. `simulate_camera.py`从视频源（摄像头或视频文件）获取图像，并保存到指定目录
2. `hik_camera.py`中的`HikCameraSimulator`类监控该目录，当有新图片出现时，将其作为视频帧输出
3. 摔倒检测模块(`examiner.py`)从模拟器读取这些图像并进行处理

## 开发者指南

### 添加新功能

如需添加新功能，请按照以下步骤：

1. 分支代码库
2. 开发新功能
3. 编写单元测试
4. 提交Pull Request

### 代码规范

- 遵循PEP 8
- 编写清晰的注释
- 提供完整的文档

# 牵心系统前端A
**小区摄像头监控预警系统的前端**

## 所用语言与框架

- JavaScript
- Vue3
- Vite

使用Vue3开发，组件库为Element Plus，地图库为Leaflet

## 安装和运行

```bash
npm install
npm run dev
```

## 项目结构

```bash
public/
├── vite.svg
src/
├── assets/
├── components/
├── App.vue
├── main.js
```

目前前端没有进行组件化，所有html内容以及页面逻辑都写在了App.vue中，后续最好进行一下组件化。
