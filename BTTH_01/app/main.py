# app/main.py
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db, engine
import models
import schemas
import service

# Khởi tạo các bảng dữ liệu trong MySQL (nếu chưa có)
models.Base.metadata.create_all(bind=engine)

app = FastAPI()


# 1. API Tạo mới Nhà kho (POST /warehouses)
@app.post(
    "/warehouses", 
    response_model=schemas.WarehouseDetailResponse, 
    status_code=status.HTTP_201_CREATED,
    summary="Tạo mới Nhà kho"
)
def create_warehouse(warehouse: schemas.WarehouseCreate, db: Session = Depends(get_db)):
    try:
        new_warehouse = service.create_warehouse(db=db, warehouse=warehouse)
        return new_warehouse
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Lỗi khi tạo nhà kho: {str(e)}"
        )


# 2. API Lấy chi tiết Nhà kho (GET /warehouses/{warehouse_id})
@app.get(
    "/warehouses/{warehouse_id}", 
    response_model=schemas.WarehouseDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Lấy thông tin chi tiết Nhà kho và danh sách kiện hàng"
)
def get_warehouse_detail(warehouse_id: int, db: Session = Depends(get_db)):
    """
    Lấy chi tiết nhà kho kèm theo toàn bộ danh sách các Kiện hàng (packages) đang lưu trữ.
    Tận dụng tính năng Lazy Loading / Relationship của SQLAlchemy để tránh câu lệnh SQL lặp.
    """
    db_warehouse = service.get_warehouse_by_id(db=db, warehouse_id=warehouse_id)
    if not db_warehouse:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy nhà kho với ID {warehouse_id}"
        )
    return db_warehouse


# 3. API Cập nhật động thông tin Kiện hàng (PATCH /packages/{package_id})
@app.patch(
    "/packages/{package_id}", 
    response_model=schemas.PackageUpdate,  # Hoặc Schema hiển thị chi tiết Package tùy cấu hình của bạn
    status_code=status.HTTP_200_OK,
    summary="Cập nhật động thông tin Kiện hàng"
)
def update_package(package_id: int, package_data: schemas.PackageUpdate, db: Session = Depends(get_db)):
    """
    Cập nhật động một hoặc nhiều trường thông tin của Kiện hàng (chỉ đè các trường thực tế được gửi lên).
    """
    # Kiểm tra sự tồn tại của kiện hàng trước khi cập nhật
    db_package = service.get_package_by_id(db=db, package_id=package_id)
    if not db_package:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy kiện hàng với ID {package_id}"
        )
    
    try:
        updated_package = service.update_package(db=db, db_package=db_package, package_data=package_data)
        return updated_package
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Lỗi khi cập nhật kiện hàng: {str(e)}"
        )


# 4. API Xóa vĩnh viễn Vận đơn (DELETE /waybills/{waybill_id})
@app.delete(
    "/waybills/{waybill_id}",
    status_code=status.HTTP_200_OK,
    summary="Xóa vĩnh viễn Vận đơn (Hard Delete)"
)
def delete_waybill(waybill_id: int, db: Session = Depends(get_db)):
    """
    Tìm kiếm và thực hiện xóa vật lý vĩnh viễn vận đơn khỏi hệ thống.
    """
    db_waybill = service.get_waybill_by_id(db=db, waybill_id=waybill_id)
    if not db_waybill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy vận đơn với ID {waybill_id}"
        )
    
    try:
        service.delete_waybill(db=db, db_waybill=db_waybill)
        return {"message": f"Đã xóa thành công vận đơn có ID {waybill_id}"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi hệ thống khi xóa vận đơn: {str(e)}"
        )