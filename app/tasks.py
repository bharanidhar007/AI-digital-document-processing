from .celery_app import celery
from .database import SessionLocal
from .models import Job, JobStatus
from .ai_clients import generate_text, generate_image
from .utils.pdf_export import render_pdf
from .utils.epub_export import render_epub
from .utils.storage import upload_bytes, presign_url
from .emailer import send_download_email
from .woo_integration import notify_woocommerce
import base64, traceback, os

@celery.task(bind=True, max_retries=3, autoretry_for=(Exception,), retry_backoff=True, retry_backoff_max=60)
def generate_for_order(self, job_id: int):
    db = SessionLocal()
    try:
        job = db.get(Job, job_id)
        if not job:
            return
        job.status = JobStatus.running
        job.progress = 5
        db.commit()

        prompt = job.prompt or f"Product {job.product_id}"
        text = generate_text(prompt)
        job.progress = 40
        db.commit()

        images_b64 = []
        for ip in (job.image_prompts or [])[:3]:
            img = generate_image(ip)
            images_b64.append(base64.b64encode(img).decode('utf-8'))
        job.progress = 70
        db.commit()

        pdf = render_pdf(title=f"Order {job.external_order_id}", body_html=text, images_base64=images_b64)
        epub = render_epub(title=f"Order {job.external_order_id}", body_html=text)

        pdf_key = f"{job_id}.pdf"
        epub_key = f"{job_id}.epub"

        upload_bytes(pdf_key, pdf, content_type='application/pdf')
        upload_bytes(epub_key, epub, content_type='application/epub+zip')

        pdf_url = presign_url(pdf_key, expires_in=3600*24*7)
        epub_url = presign_url(epub_key, expires_in=3600*24*7)

        job.status = JobStatus.finished
        job.progress = 100
        job.result = {'pdf_key': pdf_key, 'epub_key': epub_key, 'pdf_url': pdf_url, 'epub_url': epub_url}
        db.commit()

        # Notify WooCommerce
        if job.external_order_id:
            try:
                notify_woocommerce(job.external_order_id, {'ai_files_pdf': pdf_url, 'ai_files_epub': epub_url})
            except Exception as e:
                print('Woo notify failed', e)

        # Send transactional email if needed (placeholder)
        send_download_email(to_email='customer@example.com', subject='Your generated files are ready', content=f"<p>Download: <a href='{pdf_url}'>PDF</a></p>")
        return job.result
    except Exception as exc:
        db.rollback()
        tb = traceback.format_exc()
        job = db.get(Job, job_id)
        if job:
            job.status = JobStatus.failed
            job.error = str(exc) + '\n' + tb
            db.commit()
        raise
    finally:
        db.close()


from datetime import datetime, timedelta
from .config import settings
from .utils.storage import s3_client

@celery.task(bind=True)
def cleanup_old_jobs(self):
    """Delete DB job records older than RETENTION_DAYS and remove S3 objects tied to them."""
    from .database import SessionLocal
    from .models import Job
    db = SessionLocal()
    try:
        cutoff = datetime.utcnow() - timedelta(days=settings.retention_days)
        old_jobs = db.query(Job).filter(Job.created_at < cutoff).all()
        s3 = s3_client()
        deleted = 0
        for job in old_jobs:
            # delete S3 objects if present in job.result
            if job.result and isinstance(job.result, dict):
                for key_field in ('pdf_key','epub_key'):
                    k = job.result.get(key_field)
                    if k:
                        try:
                            s3.delete_object(Bucket=settings.s3_bucket, Key=k)
                        except Exception as e:
                            print('Failed to delete S3 object', k, e)
            db.delete(job)
            deleted += 1
        db.commit()
        print(f'GDPR cleanup removed {deleted} jobs and associated S3 objects.')
        return {'deleted': deleted}
    except Exception as e:
        db.rollback()
        print('Cleanup failed', e)
        raise
    finally:
        db.close()
