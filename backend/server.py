import json
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, request, abort, send_file
from flask_sock import Sock, Server
from config import PICTURE_DIR, FALL_RECORD_FILE, PORT
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from typing import List
from fastapi.responses import FileResponse

def server(fqueue):
    app = Flask(__name__)
    sock = Sock(app)

    @sock.route('/connect')
    def connect(ws: Server):
        # cap = cv2.VideoCapture(CAMERA)
        # while cap.isOpened():
        #     success, frame = cap.read()
        #     if success:
        # 将帧转换为JPEG格式的二进制编码
        while True:
            frame = fqueue.get()
        #         _, jpg_buffer = cv2.imencode('.jpg', frame)
        #
        #         # 将二进制编码转换为bytes类型
        #         frame = jpg_buffer.tobytes()
            ws.send(frame)

    @app.route('/checkall', methods=["POST"])
    def checkall():
        with open(FALL_RECORD_FILE, 'r+') as f:
            data = json.load(f)
            return data

    @app.route('/update', methods=["POST"])
    def update():
        # 获取要更新的数据项
        record = json.loads(request.data)
        record0 = record["record"]
        user = record["user"]

        with open(FALL_RECORD_FILE, 'r+') as f:
            data = json.load(f)
            for r in data:
                if r["record"] == record0 and r["user"] == user:
                    r["is_clicked"] = 1
                    f.seek(0, 0)
                    json.dump(data, f, indent=4)
        return {}

    @app.route('/download/<filename>', methods=["POST", "GET"])
    def download(filename):
        # 如果没有提供文件名，返回400错误
        if not filename:
            abort(400, description="Filename is required")

        # 验证文件名安全性
        if '..' in filename or filename.startswith('/'):
            abort(400, description="Invalid filename")

        # 构造文件路径
        file_path = os.path.join(PICTURE_DIR, filename)

        # 验证文件是否在允许的目录中
        if not os.path.abspath(file_path).startswith(os.path.abspath(PICTURE_DIR)):
            abort(403, description="Access denied")

        try:
            # 检查文件是否存在
            if not os.path.exists(file_path):
                abort(404, description="File not found")
                
            # 发送文件
            return send_file(file_path, as_attachment=True)

        except Exception as e:
            abort(500, description=f"Error serving file: {str(e)}")

    @app.get("/images/{filename}")
    async def get_image(filename: str):
        file_path = os.path.join(PICTURE_DIR, filename)
        # 安全检查：确保文件路径在允许的目录内
        if not os.path.abspath(file_path).startswith(os.path.abspath(PICTURE_DIR)):
            raise HTTPException(status_code=400, detail="Invalid file path")
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Image not found")
        return FileResponse(file_path)

    app.run(port=PORT)