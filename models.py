from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Date, Text
from sqlalchemy.orm import relationship
from database import Base

class Users(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True)
    username = Column(String, unique=True)
    first_name = Column(String)
    last_name = Column(String)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    role = Column(String)
    phone_number = Column(String)

    # Relationships
    doctor_appointments = relationship(
        "Appointments", back_populates="doctor", foreign_keys="Appointments.doctor_id"
    )
    patient_appointments = relationship(
        "Appointments", back_populates="patient", foreign_keys="Appointments.patient_id"
    )


class Appointments(Base):
    __tablename__ = 'appointments'

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    doctor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    appointment_date = Column(Date, nullable=False)
    serial = Column(Integer, nullable=False)
    status = Column(String(20), default="pending")  # pending / completed / cancelled
    notes = Column(Text)
    created_at = Column(Date, default=None)
    updated_at = Column(Date, default=None)

    # Relationships
    patient = relationship("Users", foreign_keys=[patient_id], back_populates="patient_appointments")
    doctor = relationship("Users", foreign_keys=[doctor_id], back_populates="doctor_appointments")
