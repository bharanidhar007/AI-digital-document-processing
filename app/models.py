from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Enum, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base
import enum

class JobStatus(str, enum.Enum):
    queued = 'queued'
    running = 'running'
    finished = 'finished'
    failed = 'failed'

class Job(Base):
    __tablename__ = 'jobs'
    id = Column(Integer, primary_key=True, index=True)
    external_order_id = Column(String, index=True, nullable=True)
    product_id = Column(String, nullable=True)
    customer_id = Column(String, nullable=True)
    prompt = Column(Text, nullable=True)
    image_prompts = Column(JSON, nullable=True)
    status = Column(Enum(JobStatus), default=JobStatus.queued)
    progress = Column(Integer, default=0)
    result = Column(JSON, nullable=True)
    error = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
