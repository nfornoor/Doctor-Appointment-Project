from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session
from models import Appointments
from database import SessionLocal
from .auth import get_current_user
from sqlalchemy.orm import joinedload
from fastapi import HTTPException

router = APIRouter(
    prefix="/doctor",
    tags=["doctor"]
)

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]


@router.get("/appointments")
async def get_doctor_appointments(user: user_dependency, db: db_dependency):
    if user.get("user_role") != "doctor":
        raise HTTPException(status_code=401, detail="Authentication Failed")

    doctor_id = user.get("id")
    appointments = (
        db.query(Appointments)
        .options(joinedload(Appointments.patient))  # <-- Load patient relationship
        .filter(Appointments.doctor_id == doctor_id)
        .all()
    )

    # Convert to JSON-serializable
    result = []
    for app in appointments:
        result.append({
            "id": app.id,
            "serial": app.serial,
            "appointment_date": app.appointment_date.strftime("%Y-%m-%d"),
            "status": app.status,
            "patient": {
                "first_name": app.patient.first_name if app.patient else "Unknown",
                "last_name": app.patient.last_name if app.patient else ""
            }
        })

    return result


@router.put("/appointments/{appointment_id}/complete")
async def mark_complete(
    user: user_dependency,
    db: db_dependency,
    appointment_id: int = Path(gt=0)
):
    if user.get("user_role") != "doctor":
        raise HTTPException(status_code=401, detail="Authentication Failed")
    appointment = db.query(Appointments).filter(Appointments.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    appointment.status = "completed"
    db.commit()
    db.refresh(appointment)
    return {"message": "Appointment marked as completed"}
