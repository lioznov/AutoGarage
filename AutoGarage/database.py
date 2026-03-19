# database.py
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime, timedelta

DATABASE_URL = "sqlite:///./autogarage.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Client(Base):
    __tablename__ = "clients"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    phone = Column(String, index=True)
    passport = Column(String)

    # Абонемент
    has_subscription = Column(Boolean, default=False)
    subscription_until = Column(DateTime, nullable=True)

    cars = relationship("Car", back_populates="client")

class Car(Base):
    __tablename__ = "cars"
    id = Column(Integer, primary_key=True, index=True)
    license_plate = Column(String, unique=True, index=True, nullable=False)
    brand = Column(String)
    client_id = Column(Integer, ForeignKey("clients.id"))
    client = relationship("Client", back_populates="cars")
    entries = relationship("LogEntry", back_populates="car")

class Tariff(Base):
    __tablename__ = "tariffs"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    rate = Column(Float, nullable=False)

class LogEntry(Base):
    __tablename__ = "log_entries"
    id = Column(Integer, primary_key=True, index=True)
    car_id = Column(Integer, ForeignKey("cars.id"))
    entry_time = Column(DateTime, default=datetime.utcnow)
    exit_time = Column(DateTime, nullable=True)
    cost = Column(Float, nullable=True)
    note = Column(String, nullable=True)  # например: "По абонементу

    car = relationship("Car", back_populates="entries")

Base.metadata.create_all(bind=engine)

# Инициализация тарифов
def init_tariffs(db):
    from sqlalchemy.orm import Session
    if db.query(Tariff).count() == 0:
        tariffs = [
            Tariff(name="Почасовой", rate=150.0),
            Tariff(name="Суточный", rate=1000.0),
            Tariff(name="Абонемент (месяц)", rate=15000.0),
        ]
        db.add_all(tariffs)
        db.commit()