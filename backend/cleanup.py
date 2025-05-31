import os
from datetime import datetime, timedelta
from sqlalchemy import and_
from database import SessionLocal
from models import FallRecord, SystemLog
from config import DATA_RETENTION_DAYS, PICTURE_DIR

def cleanup_old_records():
    """清理超过保留期限的记录"""
    db = SessionLocal()
    try:
        # 计算截止时间
        cutoff_date = datetime.utcnow() - timedelta(days=DATA_RETENTION_DAYS)
        
        # 获取需要删除的记录
        old_records = db.query(FallRecord).filter(
            FallRecord.created_at < cutoff_date
        ).all()
        
        # 删除关联的图片文件
        for record in old_records:
            for image_path in record.images:
                full_path = os.path.join(PICTURE_DIR, image_path)
                if os.path.exists(full_path):
                    try:
                        os.remove(full_path)
                    except Exception as e:
                        log_error("cleanup", f"Failed to delete image {image_path}: {str(e)}")
        
        # 删除数据库记录
        db.query(FallRecord).filter(
            FallRecord.created_at < cutoff_date
        ).delete()
        
        # 删除旧的系统日志
        db.query(SystemLog).filter(
            SystemLog.timestamp < cutoff_date
        ).delete()
        
        db.commit()
        
    except Exception as e:
        db.rollback()
        log_error("cleanup", f"Cleanup failed: {str(e)}")
    finally:
        db.close()

def log_error(module: str, message: str, exception_details: str = None):
    """记录错误日志到数据库"""
    db = SessionLocal()
    try:
        log = SystemLog(
            module=module,
            level="ERROR",
            message=message,
            exception_details=exception_details
        )
        db.add(log)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Failed to log error: {str(e)}")
    finally:
        db.close()

if __name__ == "__main__":
    cleanup_old_records() 