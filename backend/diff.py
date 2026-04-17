import os
import difflib
from . import database, crud

def generate_diff(device_id: int, version_a: int, version_b: int) -> str:
    db = database.SessionLocal()
    backups = crud.get_backups(db, device_id)
    db.close()
    
    file_a = next((b.file_path for b in backups if b.version == version_a), None)
    file_b = next((b.file_path for b in backups if b.version == version_b), None)
    
    if not file_a or not file_b:
        return "Error: Cannot find one or both versions."
    
    with open(file_a, "r", encoding="utf-8") as fa, open(file_b, "r", encoding="utf-8") as fb:
        lines_a = fa.readlines()
        lines_b = fb.readlines()
        
    diff = difflib.unified_diff(
        lines_a, lines_b, 
        fromfile=f"v{version_a}", tofile=f"v{version_b}",
        lineterm=""
    )
    
    return "\n".join(diff)
