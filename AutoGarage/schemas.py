# schemas.py
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ClientCreate(BaseModel):
    full_name: str
    phone: str
    passport: str

class ClientOut(BaseModel):
    id: int
    full_name: str
    phone: str

    class Config:
        from_attributes = True

class CarCreate(BaseModel):
    license_plate: str
    brand: str
    client_id: int

class CarOut(BaseModel):
    id: int
    license_plate: str
    brand: str
    client: ClientOut

    class Config:
        from_attributes = True

class TariffOut(BaseModel):
    id: int
    name: str
    rate: float

    class Config:
        from_attributes = True

class LogEntryCreate(BaseModel):
    car_id: int

class LogEntryOut(BaseModel):
    id: int
    car_id: int
    license_plate: str
    entry_time: datetime
    exit_time: Optional[datetime]
    cost: Optional[float]

    class Config:
        from_attributes = True