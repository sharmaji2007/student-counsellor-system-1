from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./aidrop.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    klass = Column(String, nullable=False)
    attendancePct = Column(Integer, nullable=False, default=0)
    testAvgPct = Column(Integer, nullable=False, default=0)
    feeStatus = Column(String, nullable=False, default="Pending")
    risk = Column(String, nullable=False, default="Unknown")


Base.metadata.create_all(bind=engine)

app = FastAPI(title="AIDROP FastAPI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    student_name: Optional[str] = None


@app.get("/")
def root():
    return {"status": "ok", "service": "aidrop-fastapi"}


@app.post("/private")
def private_chat(req: ChatRequest):
    if not req.student_name:
        return {"reply": "Please provide the relevant student details so AIDROP can process your request."}
    return {
        "reply": (
            f"I hear you. It's completely okay to feel this way about {req.student_name}. "
            "Let’s take it one step at a time: short breaks, a simple study plan, and "
            "someone you trust to talk to. You’ve got this — I’m here with you."
        )
    }


@app.post("/public")
def public_chat(req: ChatRequest):
    name = req.student_name or "the student"
    return {
        "reply": (
            f"For {name}, I recommend: (1) clarify learning outcomes, (2) short weekly formative checks, "
            "(3) targeted practice on weak areas, and (4) timely faculty feedback summarised into actions."
        )
    }


@app.get("/predict")
def predict(student_name: Optional[str] = None):
    if not student_name:
        return {"summary": "Please provide the relevant student details so AIDROP can process your request."}
    db = SessionLocal()
    try:
        stu = db.query(Student).filter(Student.name == student_name).first()
        if not stu:
            return {"summary": f"No data found for {student_name}. Provide attendance/test details."}
        score = (stu.attendancePct + stu.testAvgPct) / 2
        risk = "High" if score < 50 else ("Moderate" if score < 70 else "Low")
        return {"summary": f"{student_name}: predicted risk {risk} (avg {score:.0f}%)."}
    finally:
        db.close()


class AssignmentReq(BaseModel):
    action: str
    student_name: Optional[str] = None
    title: Optional[str] = None


@app.post("/assignment")
def assignment(req: AssignmentReq):
    if not req.student_name:
        return {"message": "Please provide the relevant student details so AIDROP can process your request."}
    return {"message": f"Assignment action '{req.action}' recorded for {req.student_name}."}


