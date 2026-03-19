# uvicorn main:app --reload
from fastapi import FastAPI, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from database import SessionLocal, init_tariffs, Client, Car, Tariff, LogEntry
from crud import create_client, create_car, record_entry, record_exit, give_subscription
from schemas import ClientCreate, CarCreate

app = FastAPI(title="Автомобильный гараж")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.on_event("startup")
def startup():
    db = next(get_db())
    init_tariffs(db)


@app.get("/", response_class=HTMLResponse)
async def root(request: Request, db: Session = Depends(get_db)):
    cars = db.query(Car).all()
    clients = db.query(Client).all()
    tariffs = db.query(Tariff).all()
    active_entries = db.query(LogEntry).filter(LogEntry.exit_time == None).all()

    return templates.TemplateResponse("index.html", {
        "request": request,
        "cars": cars,
        "clients": clients,
        "tariffs": tariffs,
        "active_entries": active_entries
    })


@app.post("/client")
async def add_client(full_name: str = Form(...), phone: str = Form(...), passport: str = Form(...),
                     db: Session = Depends(get_db)):
    create_client(db, ClientCreate(full_name=full_name, phone=phone, passport=passport))
    return RedirectResponse("/", status_code=303)


@app.post("/car")
async def add_car(license_plate: str = Form(...), brand: str = Form(...), client_id: int = Form(...),
                  db: Session = Depends(get_db)):
    create_car(db, CarCreate(license_plate=license_plate, brand=brand, client_id=client_id))
    return RedirectResponse("/", status_code=303)


@app.post("/entry/{car_id}")
async def entry(car_id: int, db: Session = Depends(get_db)):
    record_entry(db, car_id)
    return RedirectResponse("/", status_code=303)


@app.post("/exit/{car_id}")
async def exit_with_tariff(car_id: int, tariff_id: int = Form(...), db: Session = Depends(get_db)):
    record_exit(db, car_id, tariff_id)
    return RedirectResponse("/", status_code=303)


@app.post("/exit/{car_id}/auto")
async def exit_by_subscription(car_id: int, db: Session = Depends(get_db)):
    record_exit(db, car_id, tariff_id=None)  # тариф не нужен
    return RedirectResponse("/", status_code=303)


@app.post("/subscription/{client_id}")
async def add_subscription(client_id: int, db: Session = Depends(get_db)):
    give_subscription(db, client_id, days=30)
    return RedirectResponse("/", status_code=303)


@app.get("/report")
async def report(request: Request, db: Session = Depends(get_db)):
    logs = db.query(LogEntry).order_by(LogEntry.entry_time.desc()).all()
    return templates.TemplateResponse("report.html", {"request": request, "logs": logs})