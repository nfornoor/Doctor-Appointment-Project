from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Path
from starlette import status
from sqlalchemy.orm import Session
from models import Appointments
from database import SessionLocal
from .auth import get_current_user

router = APIRouter(
    prefix="/doctor",
    tags=["doctor"]
)

# ----------------------------
# Database Dependency
# ----------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

# ----------------------------
# Get All Appointments for Doctor
# ----------------------------
@router.get("/appointments", status_code=status.HTTP_200_OK)
async def get_doctor_appointments(user: user_dependency, db: db_dependency):
    if user is None or user.get("user_role") != "doctor":
        raise HTTPException(status_code=401, detail="Authentication Failed")

    doctor_id = user.get("id")
    appointments = db.query(Appointments).filter(Appointments.doctor_id == doctor_id).all()
    return appointments


# ----------------------------
# Mark Appointment as Completed
# ----------------------------
@router.put("/appointments/{appointment_id}/complete", status_code=status.HTTP_200_OK)
async def mark_appointment_complete(
    user: user_dependency,
    db: db_dependency,
    appointment_id: int = Path(gt=0)
):
    if user is None or user.get("user_role") != "doctor":
        raise HTTPException(status_code=401, detail="Authentication Failed")

    appointment = db.query(Appointments).filter(Appointments.id == appointment_id).first()

    if appointment is None:
        raise HTTPException(status_code=404, detail="Appointment not found")

    # Update the status instead of deleting
    appointment.status = "completed"
    db.commit()
    db.refresh(appointment)

    return {"message": "Appointment marked as completed."}
