"""
Database Configuration Module
SQLAlchemy setup for MySQL connection and ORM models
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Enum, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

# Database connection string
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+mysqlconnector://pptx_user:secure_password@localhost:3306/pptx_automation"
)

# Create engine with connection pooling
engine = create_engine(
    DATABASE_URL,
    echo=os.getenv("SQL_ECHO", "False") == "True",
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all models
Base = declarative_base()


# Models
class User(Base):
    """User model"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    presentations = relationship("Presentation", back_populates="user", cascade="all, delete-orphan")


class Presentation(Base):
    """Presentation model"""
    __tablename__ = "presentations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    status = Column(
        Enum("PENDING", "PROCESSING", "COMPLETED", "FAILED", name="presentation_status"),
        default="PENDING",
        index=True
    )
    file_url = Column(String(500), nullable=True)
    error_message = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="presentations")
    slide_contents = relationship("SlideContent", back_populates="presentation", cascade="all, delete-orphan")


class SlideContent(Base):
    """Slide content model"""
    __tablename__ = "slide_contents"

    id = Column(Integer, primary_key=True, index=True)
    presentation_id = Column(Integer, ForeignKey("presentations.id", ondelete="CASCADE"), nullable=False, index=True)
    slide_number = Column(Integer, nullable=False, index=True)
    header = Column(String(255), nullable=False)
    body_text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    presentation = relationship("Presentation", back_populates="slide_contents")
    
    # Unique constraint for presentation_id and slide_number
    __table_args__ = (
        __import__('sqlalchemy').UniqueConstraint('presentation_id', 'slide_number', name='unique_slide_per_presentation'),
    )


def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database (create tables)"""
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully!")
