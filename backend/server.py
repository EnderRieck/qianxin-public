import json
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flask import Flask, request, abort, send_file
from flask_sock import Sock, Server
from fastapi.responses import FileResponse
from fastapi import HTTPException
from config import PICTURE_DIR, PORT
from database import SessionLocal
from models import FallRecord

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
        db = SessionLocal()
        try:
            records = db.query(FallRecord).order_by(FallRecord.record_time.desc()).all()
            return [{
                "record": record.record_time,
                "user": record.user,
                "is_clicked": record.is_clicked
            } for record in records]
        finally:
            db.close()

    @app.route('/update', methods=["POST"])
    def update():
        record = json.loads(request.data)
        record_time = record["record"]
        user = record["user"]

        db = SessionLocal()
        try:
            record = db.query(FallRecord).filter(
                FallRecord.record_time == record_time,
                FallRecord.user == user
            ).first()
            
            if record:
                record.is_clicked = True
                db.commit()
            return {}
        finally:
            db.close()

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