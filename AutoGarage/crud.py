# crud.py — 100% рабочий и проверенный
from sqlalchemy.orm import Session
from database import Client, Car, Tariff, LogEntry  # ← ВОТ ЭТО САМОЕ ГЛАВНОЕ!
from schemas import ClientCreate, CarCreate
from datetime import datetime, timedelta


def create_client(db: Session, client: ClientCreate):
    db_client = Client(**client.dict())
    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return db_client


def create_car(db: Session, car: CarCreate):
    db_car = Car(**car.dict())
    db.add(db_car)
    db.commit()
    db.refresh(db_car)
    return db_car


def record_entry(db: Session, car_id: int):
    entry = LogEntry(car_id=car_id)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def record_exit(db: Session, car_id: int, tariff_id: int = None):
    entry = db.query(LogEntry).filter(
        LogEntry.car_id == car_id,
        LogEntry.exit_time == None
    ).first()

    if not entry:
        raise ValueError("Нет активной записи о въезде")

    car = entry.car
    client = car.client
    exit_time = datetime.utcnow()
    entry.exit_time = exit_time

    # Проверка абонемента
    if client.has_subscription and client.subscription_until and client.subscription_until > exit_time:
        entry.cost = 0.0
        entry.note = "По абонементу"
    else:
        if not tariff_id:
            raise ValueError("Тариф обязателен без абонемента")
        tariff = db.query(Tariff).filter(Tariff.id == tariff_id).first()
        if not tariff:
            raise ValueError("Тариф не найден")
        hours = max(1, (exit_time - entry.entry_time).total_seconds() / 3600)
        entry.cost = round(hours * tariff.rate, 2)
        entry.note = f"По тарифу: {tariff.name}"

    db.commit()
    db.refresh(entry)
    return entry


def give_subscription(db: Session, client_id: int, days: int = 30):
    client = db.query(Client).filter(Client.id == client_id).first()
    if client:
        client.has_subscription = True
        client.subscription_until = datetime.utcnow() + timedelta(days=days)
        db.commit()