# app/service.py
from sqlalchemy.orm import Session
import models
import schemas

# 1. Các nghiệp vụ tương tác với Warehouse (Nhà kho)
def create_warehouse(db: Session, warehouse: schemas.WarehouseCreate) -> models.WarehouseModel:
    db_warehouse = models.WarehouseModel(**warehouse.model_dump())
    try:
        db.add(db_warehouse)
        db.commit()
        db.refresh(db_warehouse)
        return db_warehouse
    except Exception as e:
        db.rollback()  
        raise e


def get_warehouse_by_id(db: Session, warehouse_id: int) -> models.WarehouseModel:
    return db.query(models.WarehouseModel).filter(models.WarehouseModel.id == warehouse_id).first()


# 2. Các nghiệp vụ tương tác với Package (Kiện hàng)
def get_package_by_id(db: Session, package_id: int) -> models.PackageModel:
    return db.query(models.PackageModel).filter(models.PackageModel.id == package_id).first()


def update_package(db: Session, db_package: models.PackageModel, package_data: schemas.PackageUpdate) -> models.PackageModel:
    # Lọc bỏ các trường không được gửi trong request body (None/Unset)
    update_data = package_data.model_dump(exclude_unset=True)
    
    for key, value in update_data.items():
        setattr(db_package, key, value)
        
    try:
        db.commit()
        db.refresh(db_package)
        return db_package
    except Exception as e:
        db.rollback()  
        raise e

# 3. Các nghiệp vụ tương tác với Waybill (Vận đơn)
def get_waybill_by_id(db: Session, waybill_id: int) -> models.WaybillModel:
    return db.query(models.WaybillModel).filter(models.WaybillModel.id == waybill_id).first()


def delete_waybill(db: Session, db_waybill: models.WaybillModel) -> None:
    try:
        db.delete(db_waybill)
        db.commit()
    except Exception as e:
        db.rollback()  # Rollback để bảo vệ tính toàn vẹn dữ liệu nếu có lỗi ràng buộc hoặc hệ thống
        raise e