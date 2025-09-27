from fastapi import APIRouter, Depends, HTTPException
from ..database import SessionLocal
from ..models import Job
from ..config import settings
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import secrets

router = APIRouter()
security = HTTPBasic()

def basic_auth(creds: HTTPBasicCredentials = Depends(security)):
    correct_user = secrets.compare_digest(creds.username, settings.admin_user)
    correct_pass = secrets.compare_digest(creds.password, settings.admin_pass)
    if not (correct_user and correct_pass):
        raise HTTPException(status_code=401, detail='Unauthorized')
    return True

@router.get('/admin/jobs')
def list_jobs(_=Depends(basic_auth)):
    db = SessionLocal()
    jobs = db.query(Job).order_by(Job.id.desc()).limit(200).all()
    return [ {'id': j.id, 'status': j.status.value, 'progress': j.progress, 'result': j.result} for j in jobs ]
