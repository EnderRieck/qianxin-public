from database import SessionLocal
from models import Camera
from schemas import indoor_camera_positions

def init_cameras():
    """初始化摄像头数据"""
    db = SessionLocal()
    try:
        # 清空现有摄像头数据
        db.query(Camera).delete()
        
        # 添加新的摄像头数据
        for idx, pos in enumerate(indoor_camera_positions):
            camera = Camera(
                id=idx,
                name=f"室内摄像头{idx}",
                type="indoor",
                location=pos,
                status="active"
            )
            db.add(camera)
        
        db.commit()
        print("摄像头数据初始化完成！")
    finally:
        db.close()

if __name__ == "__main__":
    init_cameras() 