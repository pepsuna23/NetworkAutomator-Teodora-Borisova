from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime

class Device(Base):
    __tablename__ = "devices"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    ip_address = Column(String, index=True)
    device_type = Column(String) # e.g. cisco_ios, mikrotik_routeros
    username = Column(String)
    password_encrypted = Column(String)
    secret_encrypted = Column(String, nullable=True) # enable password
    port = Column(Integer, default=22)
    protocol = Column(String, default="ssh") # ssh or telnet
    created_at = Column(DateTime, default=datetime.utcnow)

class LogEntry(Base):
    __tablename__ = "logs"
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"))
    task_name = Column(String)
    status = Column(String) # success, failed
    output = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
    device = relationship("Device")

class BackupFile(Base):
    __tablename__ = "backups"
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"))
    file_path = Column(String)
    version = Column(Integer)
    timestamp = Column(DateTime, default=datetime.utcnow)
    device = relationship("Device")

class ScheduledJob(Base):
    __tablename__ = "scheduled_jobs"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    job_type = Column(String) # command or backup
    command = Column(String, nullable=True)
    schedule_expression = Column(String) # cron like
    device_ids = Column(String) # comma separated device ids
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
