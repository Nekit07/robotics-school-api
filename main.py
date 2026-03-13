from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from typing import List, Optional

# ==========================================
# 1. Database Configuration (SQLAlchemy)
# ==========================================
SQLALCHEMY_DATABASE_URL = "sqlite:///./school_manager.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ==========================================
# 2. Database Models
# ==========================================
class DBStudent(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    age = Column(Integer)
    course = Column(String)


class DBHardwareKit(Base):
    __tablename__ = "hardware_kits"

    id = Column(Integer, primary_key=True, index=True)
    kit_name = Column(String, index=True)  # e.g., "Arduino Uno Rev3", "Sensor Pack"
    is_available = Column(Boolean, default=True)
    assigned_to_id = Column(Integer, ForeignKey("students.id"), nullable=True)


# Create tables in the SQLite database
Base.metadata.create_all(bind=engine)


# ==========================================
# 3. Pydantic Schemas (Data Validation)
# ==========================================
class StudentBase(BaseModel):
    name: str = Field(..., example="Alex Smith")
    age: int = Field(..., ge=6, le=15, description="Student age must be between 6 and 15")
    course: str = Field(..., example="Intro to Arduino & C++")


class StudentCreate(StudentBase):
    pass


class StudentResponse(StudentBase):
    id: int

    model_config = {"from_attributes": True}


class KitBase(BaseModel):
    kit_name: str
    is_available: bool = True
    assigned_to_id: Optional[int] = None


class KitResponse(KitBase):
    id: int

    model_config = {"from_attributes": True}


# ==========================================
# 4. FastAPI Application & Routes
# ==========================================
app = FastAPI(
    title="Robotics School API",
    description="REST API for managing students and hardware inventory (Arduino kits).",
    version="1.0.0"
)

from fastapi.responses import RedirectResponse

@app.get("/", include_in_schema=False)
def root():
    """Redirect to the API documentation."""
    return RedirectResponse(url="/docs")

# Dependency to get the database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/students/", response_model=StudentResponse, tags=["Students"])
def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    """Register a new student for a programming or robotics course."""
    db_student = DBStudent(**student.model_dump())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student


@app.get("/students/", response_model=List[StudentResponse], tags=["Students"])
def get_all_students(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    """Retrieve a list of all enrolled students."""
    return db.query(DBStudent).offset(skip).limit(limit).all()


@app.post("/inventory/", response_model=KitResponse, tags=["Inventory"])
def add_hardware_kit(kit_name: str, db: Session = Depends(get_db)):
    """Add a new hardware kit (e.g., Arduino set) to the school's inventory."""
    new_kit = DBHardwareKit(kit_name=kit_name)
    db.add(new_kit)
    db.commit()
    db.refresh(new_kit)
    return new_kit


@app.put("/inventory/{kit_id}/assign/", response_model=KitResponse, tags=["Inventory"])
def assign_kit_to_student(kit_id: int, student_id: int, db: Session = Depends(get_db)):
    """Assign a specific hardware kit to a student."""
    kit = db.query(DBHardwareKit).filter(DBHardwareKit.id == kit_id).first()
    student = db.query(DBStudent).filter(DBStudent.id == student_id).first()

    if not kit:
        raise HTTPException(status_code=404, detail="Hardware kit not found")
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    if not kit.is_available:
        raise HTTPException(status_code=400, detail="Kit is already assigned to someone else")

    kit.is_available = False
    kit.assigned_to_id = student.id
    db.commit()
    db.refresh(kit)
    return kit