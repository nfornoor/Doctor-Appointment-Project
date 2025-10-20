from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import Annotated
from database import SessionLocal
from models import Appointments
from .auth import get_current_user

router = APIRouter(
    prefix='/patient',
    tags=['patient']
)

templates = Jinja2Templates(directory="templates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

@router.get("/patientlist")
def patient_list(
    request: Request,
    user: user_dependency,
    db: db_dependency
):
    if user['user_role'] == 'doctor':
        appointments = db.query(Appointments).filter(Appointments.doctor_id == user['id']).all()
    else:
        appointments = db.query(Appointments).filter(Appointments.patient_id == user['id']).all()

    return templates.TemplateResponse(
        "patientlist.html",
        {"request": request, "appointments": appointments, "user": user}
    )
