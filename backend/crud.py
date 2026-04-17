from sqlalchemy.orm import Session
from . import models, schemas, security

def get_device(db: Session, device_id: int):
    return db.query(models.Device).filter(models.Device.id == device_id).first()

def get_devices(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Device).offset(skip).limit(limit).all()

def create_device(db: Session, device: schemas.DeviceCreate):
    enc_password = security.encrypt_password(device.password)
    enc_secret = security.encrypt_password(device.secret) if device.secret else None
    
    db_device = models.Device(
        name=device.name,
        ip_address=device.ip_address,
        device_type=device.device_type,
        username=device.username,
        password_encrypted=enc_password,
        secret_encrypted=enc_secret,
        port=device.port,
        protocol=device.protocol
    )
    db.add(db_device)
    db.commit()
    db.refresh(db_device)
    return db_device

def delete_device(db: Session, device_id: int):
    device = get_device(db, device_id)
    if device:
        db.delete(device)
        db.commit()
    return device

def create_log(db: Session, device_id: int, task_name: str, status: str, output: str):
    log = models.LogEntry(device_id=device_id, task_name=task_name, status=status, output=output)
    db.add(log)
    db.commit()
    db.refresh(log)
    return log

def get_logs(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.LogEntry).order_by(models.LogEntry.timestamp.desc()).offset(skip).limit(limit).all()

def get_backups(db: Session, device_id: int = None):
    query = db.query(models.BackupFile)
    if device_id:
        query = query.filter(models.BackupFile.device_id == device_id)
    return query.order_by(models.BackupFile.timestamp.desc()).all()

def create_backup_record(db: Session, device_id: int, file_path: str, version: int):
    backup = models.BackupFile(device_id=device_id, file_path=file_path, version=version)
    db.add(backup)
    db.commit()
    db.refresh(backup)
    return backup
