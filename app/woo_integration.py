import hmac
import hashlib
from .config import settings
import requests

def verify_woo_signature(payload_body: bytes, signature_header: str) -> bool:
    secret = (settings.woo_secret or '').encode('utf-8')
    computed = hmac.new(secret, payload_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(computed, signature_header)

def notify_woocommerce(order_id: int, metadata: dict):
    if not (settings.woo_base_url and settings.woo_consumer_key and settings.woo_consumer_secret):
        return None
    url = f"{settings.woo_base_url}/wp-json/wc/v3/orders/{order_id}"
    data = {"meta_data": [{"key": k, "value": v} for k, v in metadata.items()]}
    r = requests.put(url, json=data, auth=(settings.woo_consumer_key, settings.woo_consumer_secret))
    r.raise_for_status()
    return r.json()
