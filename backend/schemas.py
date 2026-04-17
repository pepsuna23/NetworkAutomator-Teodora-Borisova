from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class DeviceBase(BaseModel):
    name: str
    ip_address: str
    device_type: str
    username: str
    port: int = 22
    protocol: str = "ssh"

class DeviceCreate(DeviceBase):
    password: str
    secret: Optional[str] = None

class Device(DeviceBase):
    id: int
    created_at: datetime
    is_online: Optional[bool] = False
    class Config:
        orm_mode = True

class DeviceAction(BaseModel):
    device_ids: List[int]
    command: str

class LogEntryBase(BaseModel):
    task_name: str
    status: str
    output: str

class LogEntry(LogEntryBase):
    id: int
    device_id: int
    timestamp: datetime
    class Config:
        orm_mode = True

class BackupBase(BaseModel):
    file_path: str
    version: int

class Backup(BackupBase):
    id: int
    device_id: int
    timestamp: datetime
    class Config:
        orm_mode = True

class ScheduleCommand(BaseModel):
    job_name: str
    device_ids: List[int]
    command: Optional[str] = None
    job_type: str # command or backup
    cron_expression: str 
