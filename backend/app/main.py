import os, secrets, uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal
import bcrypt, jwt
from fastapi import FastAPI, Depends, HTTPException, Form, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from fastapi.staticfiles import StaticFiles
from PIL import Image
from pydantic import BaseModel, Field
from sqlalchemy import select
from .db import Base, engine, Session, User, Complaint
from .rules import distance_m, priority
from .model import predict

SECRET = os.getenv("SECRET_KEY") or secrets.token_hex(32)
UPLOADS = Path("uploads")
UPLOADS.mkdir(exist_ok=True)
Base.metadata.create_all(engine)

app = FastAPI(title="CivicFix")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])
app.mount("/uploads", StaticFiles(directory=UPLOADS), name="uploads")

def get_db():
    with Session() as db:
        yield db

def current_user(cred=Depends(HTTPBearer()), db=Depends(get_db)):
    try:
        uid = int(jwt.decode(cred.credentials, SECRET, algorithms=["HS256"])["sub"])
    except jwt.PyJWTError:
        raise HTTPException(401, "Please log in again")
    user = db.get(User, uid)
    if not user:
        raise HTTPException(401, "Please log in again")
    return user

class Credentials(BaseModel):
    email: str = Field(min_length=5)
    password: str = Field(min_length=8, max_length=64)

@app.post("/auth/register", status_code=201)
def register(c: Credentials, db=Depends(get_db)):
    if db.scalar(select(User).where(User.email == c.email)):
        raise HTTPException(409, "Email already registered")
    db.add(User(email=c.email, password_hash=bcrypt.hashpw(c.password.encode(), bcrypt.gensalt()).decode()))
    db.commit()
    return {"message": "Registered"}

@app.post("/auth/login")
def login(c: Credentials, db=Depends(get_db)):
    user = db.scalar(select(User).where(User.email == c.email))
    if not user or not bcrypt.checkpw(c.password.encode(), user.password_hash.encode()):
        raise HTTPException(401, "Wrong email or password")
    token = jwt.encode({"sub": str(user.id), "exp": datetime.now(timezone.utc) + timedelta(hours=8)}, SECRET, algorithm="HS256")
    return {"token": token, "role": user.role}

def show(c, db):
    reports = 1 + len(db.scalars(select(Complaint.id).where(Complaint.parent_id == c.id)).all())
    data = {k: getattr(c, k) for k in Complaint.__table__.columns.keys()}
    return data | {"reports": reports, "priority": priority(c.category, reports, c.created_at, c.near_sensitive)}

@app.post("/complaints", status_code=201)
def create(category: Literal["pothole", "garbage"] = Form(), description: str = Form(min_length=5),
           latitude: float = Form(ge=-90, le=90), longitude: float = Form(ge=-180, le=180),
           near_sensitive: bool = Form(False), photo: UploadFile = File(),
           user=Depends(current_user), db=Depends(get_db)):
    if photo.size > 5_000_000:
        raise HTTPException(413, "Photo must be under 5 MB")
    try:
        image = Image.open(photo.file).convert("RGB")
    except Exception:
        raise HTTPException(400, "That file is not a valid image")
    label, confidence = predict(image)
    name = f"{uuid.uuid4().hex}.jpg"
    image.save(UPLOADS / name)  # re-saving drops the photo's hidden metadata
    same = db.scalars(select(Complaint).where(Complaint.category == category, Complaint.status != "resolved", Complaint.parent_id.is_(None)))
    parent = next((p.id for p in same if distance_m(latitude, longitude, p.latitude, p.longitude) <= 30), None)
    c = Complaint(user_id=user.id, parent_id=parent, category=category, description=description, latitude=latitude,
                  longitude=longitude, near_sensitive=near_sensitive, image=name, ai_label=label, confidence=confidence)
    db.add(c)
    db.commit()
    return show(c, db)

@app.get("/complaints")
def list_all(user=Depends(current_user), db=Depends(get_db)):
    q = select(Complaint)
    q = q.where(Complaint.parent_id.is_(None)) if user.role == "officer" else q.where(Complaint.user_id == user.id)
    return sorted((show(c, db) for c in db.scalars(q)), key=lambda c: -c["priority"])

class Status(BaseModel):
    status: Literal["open", "in_progress", "resolved"]

@app.patch("/complaints/{cid}/status")
def set_status(cid: int, s: Status, user=Depends(current_user), db=Depends(get_db)):
    if user.role != "officer":
        raise HTTPException(403, "Officers only")
    c = db.get(Complaint, cid)
    if not c:
        raise HTTPException(404, "Complaint not found")
    c.status = s.status
    for child in db.scalars(select(Complaint).where(Complaint.parent_id == cid)):
        child.status = s.status
    db.commit()
    return show(c, db)
