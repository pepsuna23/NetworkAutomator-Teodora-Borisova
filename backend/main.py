import os
import socket
import asyncio
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from . import models, schemas, crud, security, network, database, diff, scheduler

# Create DB tables
models.Base.metadata.create_all(bind=database.engine)

DEVICE_STATUS = {}

def update_device_status():
    db = database.SessionLocal()
    devices = crud.get_devices(db)
    db.close()
    for d in devices:
        try:
            with socket.create_connection((d.ip_address, d.port), timeout=1.5):
                DEVICE_STATUS[d.id] = True
        except Exception:
            DEVICE_STATUS[d.id] = False

# Initialize Scheduler
scheduler.init_scheduler()
scheduler.scheduler.add_job(update_device_status, 'interval', seconds=10, id="ping_check")
update_device_status() # Initial run

app = FastAPI(title="Network Automator")

# Enable CORS for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/static", StaticFiles(directory=FRONTEND_PATH), name="static")

# Dependency
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/", response_class=HTMLResponse)
async def read_index():
    with open(os.path.join(FRONTEND_PATH, "index.html"), "r", encoding="utf-8") as f:
        return f.read()

@app.get("/api/devices", response_model=list[schemas.Device])
def read_devices(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    devices = crud.get_devices(db, skip=skip, limit=limit)
    res = []
    for d in devices:
        d_dict = {c.name: getattr(d, c.name) for c in d.__table__.columns}
        d_dict['is_online'] = DEVICE_STATUS.get(d.id, False)
        res.append(d_dict)
    return res

@app.post("/api/devices", response_model=schemas.Device)
def create_device(device: schemas.DeviceCreate, db: Session = Depends(get_db)):
    return crud.create_device(db=db, device=device)

@app.delete("/api/devices/{device_id}")
def delete_device(device_id: int, db: Session = Depends(get_db)):
    crud.delete_device(db, device_id)
    return {"status": "success"}

@app.post("/api/execute")
async def execute_command(action: schemas.DeviceAction, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    # Trigger background tasks to avoid blocking UI
    devices = []
    for d_id in action.device_ids:
        device = crud.get_device(db, d_id)
        if device:
            devices.append(device)
    
    if not devices:
        raise HTTPException(status_code=404, detail="No valid devices found")

    background_tasks.add_task(network.batch_execute, devices, action.command)
    return {"message": f"Execution started for {len(devices)} devices"}

@app.post("/api/backup")
async def trigger_backup(action: schemas.DeviceAction, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    devices = []
    for d_id in action.device_ids:
        device = crud.get_device(db, d_id)
        if device:
            devices.append(device)
    
    background_tasks.add_task(network.batch_backup, devices)
    return {"message": f"Backup started for {len(devices)} devices"}

@app.get("/api/logs", response_model=list[schemas.LogEntry])
def read_logs(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_logs(db, skip=skip, limit=limit)

@app.get("/api/backups", response_model=list[schemas.Backup])
def list_backups(device_id: int = None, db: Session = Depends(get_db)):
    return crud.get_backups(db, device_id=device_id)

@app.get("/api/backups/content")
def get_backup_content(file_path: str):
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    with open(file_path, "r", encoding="utf-8") as f:
        return {"content": f.read()}

@app.get("/api/backups/diff")
def get_backup_diff(device_id: int, v1: int, v2: int):
    diff_text = diff.generate_diff(device_id, v1, v2)
    return {"diff": diff_text}
