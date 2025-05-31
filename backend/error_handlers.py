from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError
from typing import Optional

class DatabaseError(HTTPException):
    def __init__(self, detail: str, status_code: int = 500):
        super().__init__(status_code=status_code, detail=f"数据库错误: {detail}")

class RecordNotFoundError(HTTPException):
    def __init__(self, record_type: str, record_id: Optional[int] = None):
        detail = f"{record_type}未找到"
        if record_id is not None:
            detail += f" (ID: {record_id})"
        super().__init__(status_code=404, detail=detail)

class ValidationError(HTTPException):
    def __init__(self, detail: str):
        super().__init__(status_code=400, detail=f"数据验证错误: {detail}")

def handle_database_error(error: SQLAlchemyError) -> None:
    """处理数据库错误"""
    error_msg = str(error)
    if "UNIQUE constraint failed" in error_msg:
        raise ValidationError("数据已存在")
    elif "FOREIGN KEY constraint failed" in error_msg:
        raise ValidationError("关联数据不存在")
    else:
        raise DatabaseError(error_msg)

def handle_record_not_found(record_type: str, record_id: Optional[int] = None) -> None:
    """处理记录未找到错误"""
    raise RecordNotFoundError(record_type, record_id)

def handle_validation_error(detail: str) -> None:
    """处理数据验证错误"""
    raise ValidationError(detail) 