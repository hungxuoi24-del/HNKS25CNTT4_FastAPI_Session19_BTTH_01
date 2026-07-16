from database import Base
from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship


class WarehouseModel(Base):
    __tablename__ = "warehouses" 
    id = Column(Integer, primary_key=True, autoincrement=True)
    warehouse_name = Column(String(100), nullable=False)
    location = Column(String, nullable=False)

    # Mối quan hệ: Một Nhà kho có thể chứa Nhiều Kiện hàng (packages) .
    packages = relationship("PackageModel", back_populates="warehouse")

class PackageModel(Base):
    __tablename__ = "packages"
    id = Column(Integer, primary_key=True, autoincrement=True)
    package_code = Column(String(100), nullable=False, unique=True)
    weight = Column(Float, nullable=False)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"))

    # Mối quan hệ: Kiện hàng thuộc về Một Nhà kho duy nhất (warehouse).
    warehouse = relationship("WarehouseModel", back_populates="packages")

    # Mối quan hệ: Kiện hàng sở hữu duy nhất Một Vận đơn chi tiết (waybill) 
    waybill = relationship("WaybillModel", back_populates="package", uselist=False)

class WaybillModel(Base):
    __tablename__ = "waybills"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tracking_number = Column(String(100), unique=True, nullable=False)
    shipping_status = Column(String, nullable=False)
    package_id = Column(Integer, ForeignKey("packages.id"), unique=True, nullable=False)

    # Mối quan hệ: Tương ứng quan hệ 1-1 với thực thể Kiện hàng (package) .
    package = relationship("PackageModel", back_populates="waybill")
    