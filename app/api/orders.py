from fastapi import APIRouter, HTTPException, Depends
from ..schemas import StartOrderRequest, JobStatus
from ..database import SessionLocal, get_db
from ..models import Job, JobStatus as JS
from ..tasks import generate_for_order
from sqlalchemy.orm import Session

router = APIRouter()

@router.post('/orders/start')
def start_order(body: StartOrderRequest):
    db = SessionLocal()
    job = Job(
        external_order_id=str(body.order_id),
        product_id=str(body.product_id),
        customer_id=str(body.customer_id),
        prompt=body.form_payload.get('prompt') if isinstance(body.form_payload, dict) else None,
        image_prompts=body.form_payload.get('image_prompts') if isinstance(body.form_payload, dict) else None,
        status=JS.queued,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    generate_for_order.delay(job.id)
    return {'job_id': job.id}

@router.get('/orders/{job_id}/status')
def order_status(job_id: int):
    db = SessionLocal()
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail='not found')
    return {'job_id': job.id, 'status': job.status.value, 'progress': job.progress, 'result': job.result, 'error': job.error}
