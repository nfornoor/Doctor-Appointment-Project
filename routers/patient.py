from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session
from typing import Annotated
from models import Appointments
from database import SessionLocal
from .auth import get_current_user
from pydantic import BaseModel
from datetime import date

router = APIRouter(
    prefix="/patient",
    tags=["patient"]
)

# DB dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

# Pydantic models
class AppointmentRequest(BaseModel):
    doctor_id: int
    appointment_date: date

class AppointmentUpdateRequest(BaseModel):
    appointment_date: date

# Stats
@router.get("/stats")
def patient_stats(user: user_dependency, db: db_dependency):
    if user.get("role") != "patient":
        return {"detail": "Unauthorized"}
    
    total = db.query(Appointments).filter(Appointments.patient_id == user["id"]).count()
    upcoming = db.query(Appointments).filter(Appointments.patient_id == user["id"], Appointments.status=="pending").count()
    completed = db.query(Appointments).filter(Appointments.patient_id == user["id"], Appointments.status=="completed").count()
    
    return {"total": total, "upcoming": upcoming, "completed": completed}

# List all appointments
@router.get("/appointments-list")
def list_appointments(user: user_dependency, db: db_dependency):
    appointments = db.query(Appointments).filter(Appointments.patient_id == user["id"]).all()
    return appointments

# Book new appointment
@router.post("/appointments")
def book_appointment(user: user_dependency, db: db_dependency, appointment: AppointmentRequest):
    if user.get("user_role") != "patient":
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    weekday = appointment.appointment_date.isoweekday()
    if weekday == 2 or weekday == 7:
        raise HTTPException(status_code=400, detail="Cannot book on Sunday or Tuesday")

    last_serial = db.query(Appointments).filter(
        Appointments.doctor_id == appointment.doctor_id,
        Appointments.appointment_date == appointment.appointment_date
    ).order_by(Appointments.serial.desc()).first()

    next_serial = 1 if not last_serial else last_serial.serial + 1

    new_app = Appointments(
        patient_id=user["id"],
        doctor_id=appointment.doctor_id,
        appointment_date=appointment.appointment_date,
        serial=next_serial,
        status="pending"
    )
    db.add(new_app)
    db.commit()
    db.refresh(new_app)
    return {"message": f"Appointment booked with serial {next_serial}"}

# Update appointment date
@router.put("/appointments/{appointment_id}")
def update_appointment(
    appointment_id: int,
    update: AppointmentUpdateRequest,
    user: user_dependency,
    db: db_dependency
):
    appointment = db.query(Appointments).filter(Appointments.id == appointment_id, Appointments.patient_id == user["id"]).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    weekday = update.appointment_date.isoweekday()
    if weekday == 2 or weekday == 7:
        raise HTTPException(status_code=400, detail="Cannot set appointment on Sunday or Tuesday")
    
    appointment.appointment_date = update.appointment_date
    db.commit()
    db.refresh(appointment)
    return {"message": "Appointment updated successfully"}

# Delete appointment
@router.delete("/appointments/{appointment_id}")
def delete_appointment(appointment_id: int, user: user_dependency, db: db_dependency):
    appointment = db.query(Appointments).filter(Appointments.id == appointment_id, Appointments.patient_id == user["id"]).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    db.delete(appointment)
    db.commit()
    return {"message": "Appointment deleted successfully"}
