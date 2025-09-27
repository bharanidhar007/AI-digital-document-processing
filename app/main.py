from fastapi import FastAPI, Request, Header, HTTPException
from .api import orders, admin
from .woo_integration import verify_woo_signature
from .database import engine
from . import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title='AI Orchestrator')
app.include_router(orders.router)
app.include_router(admin.router)

@app.post('/webhook/woocommerce')
async def woo_webhook(request: Request, x_wc_signature: str = Header(None)):
    body = await request.body()
    # Verify if secret provided
    if (x_wc_signature is None) or (not verify_woo_signature(body, x_wc_signature)):
        raise HTTPException(status_code=401, detail='Invalid signature')
    payload = await request.json()
    order_id = payload.get('id')
    form_payload = {}
    # woo meta_data can be list of {key,value}
    meta = payload.get('meta_data', [])
    if isinstance(meta, list):
        try:
            form_payload = {m.get('key'): m.get('value') for m in meta}
        except:
            form_payload = {}
    # create job
    from .database import SessionLocal
    db = SessionLocal()
    job = models.Job(
        external_order_id=str(order_id),
        product_id=str(payload.get('line_items',[{}])[0].get('product_id')),
        customer_id=str(payload.get('customer_id')),
        prompt=form_payload.get('prompt'),
        image_prompts=form_payload.get('image_prompts'),
        status=models.JobStatus.queued,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    from .tasks import generate_for_order
    generate_for_order.delay(job.id)
    return {'status': 'started', 'job_id': job.id}
