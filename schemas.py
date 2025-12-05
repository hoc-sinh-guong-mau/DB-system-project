
from datetime import date
from typing import Optional
from pydantic import BaseModel, field_validator, ValidationError


class ProductBase(BaseModel):
    ten_san_pham: str
    mo_ta: Optional[str] = None
    gia_ban: float

    @field_validator("ten_san_pham")
    def name_not_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Tên sản phẩm không được để trống.")
        return v.strip()

    @field_validator("gia_ban")
    def price_non_negative(cls, v: float) -> float:
        if v is None or v < 0:
            raise ValueError("Giá bán phải >= 0.")
        return v


class ProductCreate(ProductBase):
    ma_san_pham: str

    @field_validator("ma_san_pham")
    def code_valid(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Mã sản phẩm không được để trống.")
        if len(v) > 10:
            raise ValueError("Mã sản phẩm tối đa 10 ký tự.")
        return v


class ProductUpdate(ProductBase):
    ma_san_pham: str
    trang_thai: Optional[str] = None

    @field_validator("ma_san_pham")
    def code_not_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Mã sản phẩm không được để trống.")
        return v.strip()


class ProductFilter(BaseModel):
    tu_khoa: Optional[str] = None
    ma_danh_muc: Optional[str] = None
    trang_thai: Optional[str] = None
    sap_xep_theo: str

    @field_validator("sap_xep_theo")
    def sort_valid(cls, v: str) -> str:
        if v not in {"Ten", "GiaTang", "GiaGiam"}:
            raise ValueError("Giá trị sắp xếp không hợp lệ.")
        return v


class RevenueFilter(BaseModel):
    ma_nguoi_ban: str
    ngay_bat_dau: date
    ngay_ket_thuc: date
    min_so_luong: int = 0

    @field_validator("ngay_ket_thuc")
    def date_range_ok(cls, v, info):
        start = info.data.get("ngay_bat_dau")
        if start and v < start:
            raise ValueError("Ngày kết thúc phải >= ngày bắt đầu.")
        return v

    @field_validator("min_so_luong")
    def min_qty_non_negative(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Số lượng tối thiểu không được âm.")
        return v


class TongTienFilter(BaseModel):
    ma_nguoi_mua: str
    ngay_bat_dau: date
    ngay_ket_thuc: date

    @field_validator("ma_nguoi_mua")
    def buyer_not_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Mã người mua không được để trống.")
        return v.strip()

    @field_validator("ngay_ket_thuc")
    def date_range_ok(cls, v, info):
        start = info.data.get("ngay_bat_dau")
        if start and v < start:
            raise ValueError("Ngày kết thúc phải >= ngày bắt đầu.")
        return v


ValidationErrorType = ValidationError
