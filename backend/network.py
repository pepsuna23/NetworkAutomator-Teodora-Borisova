import os
import concurrent.futures
from datetime import datetime
from netmiko import ConnectHandler
from sqlalchemy.orm import Session
from . import database, crud, models, security

BACKUPS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "backups")
os.makedirs(BACKUPS_DIR, exist_ok=True)

def get_netmiko_device(device: models.Device):
    password = security.decrypt_password(device.password_encrypted)
    secret = security.decrypt_password(device.secret_encrypted) if device.secret_encrypted else ""
    return {
        "device_type": device.device_type,
        "host": device.ip_address,
        "username": device.username,
        "password": password,
        "secret": secret,
        "port": device.port,
        "protocol": device.protocol,
        "global_delay_factor": 2 # Good for slower devices
    }

def _execute_single(device_id: int, command: str):
    db: Session = database.SessionLocal()
    device = crud.get_device(db, device_id)
    if not device:
        db.close()
        return

    netmiko_dev = get_netmiko_device(device)
    
    try:
        with ConnectHandler(**netmiko_dev) as conn:
            if netmiko_dev["secret"]:
                conn.enable()
            output = conn.send_command(command)
        crud.create_log(db, device_id, f"Executed: {command}", "SUCCESS", output)
    except Exception as e:
        crud.create_log(db, device_id, f"Executed: {command}", "FAILED", str(e))
    finally:
        db.close()

def batch_execute(devices: list[models.Device], command: str):
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        for dev in devices:
            executor.submit(_execute_single, dev.id, command)

def _backup_single(device_id: int):
    db: Session = database.SessionLocal()
    device = crud.get_device(db, device_id)
    if not device:
        db.close()
        return

    netmiko_dev = get_netmiko_device(device)
    timestamp_str = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    
    try:
        with ConnectHandler(**netmiko_dev) as conn:
            if netmiko_dev["secret"]:
                conn.enable()
            # Most devices use 'show running-config'. For mikrotik it's 'export'
            cmd = "export" if "mikrotik" in device.device_type else "show running-config"
            output = conn.send_command(cmd)
            
            device_dir = os.path.join(BACKUPS_DIR, f"{device.name}_{device.ip_address}")
            os.makedirs(device_dir, exist_ok=True)
            
            # Determine version
            existing_backups = crud.get_backups(db, device_id)
            version = 1 if not existing_backups else existing_backups[0].version + 1
            
            filename = f"config_v{version}_{timestamp_str}.txt"
            filepath = os.path.join(device_dir, filename)
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(output)
            
            crud.create_backup_record(db, device_id, filepath, version)
            crud.create_log(db, device_id, "Backup config", "SUCCESS", f"Saved to {filename}")

    except Exception as e:
        crud.create_log(db, device_id, "Backup config", "FAILED", str(e))
    finally:
        db.close()

def batch_backup(devices: list[models.Device]):
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        for dev in devices:
            executor.submit(_backup_single, dev.id)
