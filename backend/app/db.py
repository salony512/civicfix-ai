import os
from datetime import datetime
from sqlalchemy import create_engine, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

# SQLite by default. For PostgreSQL set DATABASE_URL (see README).
URL = os.getenv("DATABASE_URL", "sqlite:///civicfix.db")
engine = create_engine(URL, connect_args={"check_same_thread": False} if URL.startswith("sqlite") else {})
Session = sessionmaker(engine)

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    role: Mapped[str] = mapped_column(default="citizen")

class Complaint(Base):
    __tablename__ = "complaints"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("complaints.id"))
    category: Mapped[str]
    description: Mapped[str]
    latitude: Mapped[float]
    longitude: Mapped[float]
    near_sensitive: Mapped[bool]
    image: Mapped[str]
    ai_label: Mapped[str]
    confidence: Mapped[float]
    status: Mapped[str] = mapped_column(default="open")
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
