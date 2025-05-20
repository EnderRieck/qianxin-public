from database import SessionLocal
from models import FallRecord
import json

def print_fall_records():
    db = SessionLocal()
    try:
        # 获取所有摔倒记录
        records = db.query(FallRecord).order_by(FallRecord.record_time.desc()).all()
        
        if not records:
            print("数据库中没有摔倒记录")
            return
            
        print(f"\n找到 {len(records)} 条摔倒记录：\n")
        
        for record in records:
            print(f"记录ID: {record.id}")
            print(f"记录时间: {record.record_time}")
            print(f"用户: {record.user}")
            print(f"是否已点击: {'是' if record.is_clicked else '否'}")
            print(f"图片列表: {json.dumps(record.images, ensure_ascii=False)}")
            if record.analysis:
                print(f"AI分析结果: {json.dumps(record.analysis, ensure_ascii=False, indent=2)}")
            print("-" * 50)
            
    finally:
        db.close()

if __name__ == "__main__":
    print_fall_records() 