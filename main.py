from fastapi import FastAPI,Request
from models import Base
from database import engine
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from routers import auth, doctor, patient,user,admin


app = FastAPI(title="Doctor Appointment System")
Base.metadata.create_all(bind=engine)

app.mount("/static", StaticFiles(directory="static"), name="static")



templates = Jinja2Templates(directory="templates")

@app.get("/home.html")
async def home(request: Request):
    return templates.TemplateResponse("home.html", {"request": request})

@app.get("/doctor_dashboard.html", response_class=HTMLResponse)
def get_doctor_dashboard(request: Request):
    return templates.TemplateResponse("doctor_dashboard.html", {"request": request})

@app.get("/book_appointment.html", response_class=HTMLResponse)
def get_bookappointment(request: Request):
    return templates.TemplateResponse("book_appointment.html", {"request": request})

@app.get("/patientlist.html", response_class=HTMLResponse)
def get_patientlist(request: Request):
    return templates.TemplateResponse("patientlist.html", {"request": request})
# Include routers
app.include_router(auth.router)
app.include_router(doctor.router)
app.include_router(patient.router)
app.include_router(user.router)
app.include_router(admin.router)