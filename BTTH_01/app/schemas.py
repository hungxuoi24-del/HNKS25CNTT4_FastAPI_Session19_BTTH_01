from pydantic import BaseModel, Field
from typing import List, Optional

# 1. Schemas dành cho Package (Kiện hàng)
# Schema cơ bản của Package
class PackageBase(BaseModel):
    package_code: str = Field(..., description="Mã kiện hàng duy nhất")
    weight: float = Field(..., gt=0, description="Khối lượng kiện hàng (phải lớn hơn 0)")
    warehouse_id: int = Field(..., description="ID của nhà kho lưu trữ")

# Schema dùng để hiển thị thông tin Package cơ bản
class PackageResponse(PackageBase):
    id: int

    class Config:
        from_attributes = True


# Schema dùng để cập nhật động (PATCH) thông tin Kiện hàng
class PackageUpdate(BaseModel):
    package_code: Optional[str] = Field(None, description="Mã kiện hàng duy nhất")
    weight: Optional[float] = Field(None, gt=0, description="Khối lượng kiện hàng")
    warehouse_id: Optional[int] = Field(None, description="ID của nhà kho lưu trữ")

    class Config:
        from_attributes = True

# 2. Schemas dành cho Waybill (Vận đơn)
# Schema cơ bản của Waybill
class WaybillBase(BaseModel):
    tracking_number: str = Field(..., description="Mã định danh vận đơn duy nhất")
    shipping_status: str = Field(..., description="Trạng thái giao hàng")
    package_id: int = Field(..., description="ID kiện hàng liên kết (Quan hệ 1-1)")

# Schema trả về thông tin vận đơn chi tiết sau khi thao tác
class WaybillResponse(WaybillBase):
    id: int

    class Config:
        from_attributes = True


# 3. Schemas dành cho Warehouse (Nhà kho)
# Schema nhận dữ liệu đầu vào để khởi tạo Nhà kho (POST /warehouses)
class WarehouseCreate(BaseModel):
    warehouse_name: str = Field(..., min_length=1, description="Tên nhà kho")
    location: str = Field(..., min_length=1, description="Địa chỉ nhà kho")


# Schema phản hồi thông tin chi tiết của một Nhà kho kèm danh sách Kiện hàng
class WarehouseDetailResponse(BaseModel):
    id: int
    warehouse_name: str
    location: str
    # Tự động map danh sách các kiện hàng nằm trong nhà kho nhờ vào relationship
    packages: List[PackageResponse] = []

    class Config:
        from_attributes = True