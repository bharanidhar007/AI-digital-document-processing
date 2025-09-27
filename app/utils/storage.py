import boto3
from botocore.client import Config
from ..config import settings

def s3_client():
    return boto3.client(
        's3',
        endpoint_url=settings.s3_endpoint,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        region_name=settings.s3_region,
        config=Config(signature_version='s3v4'),
        verify=settings.s3_use_ssl,
    )

def upload_bytes(key: str, data: bytes, content_type: str = 'application/octet-stream') -> None:
    client = s3_client()
    client.put_object(Bucket=settings.s3_bucket, Key=key, Body=data, ContentType=content_type)

def presign_url(key: str, expires_in: int = 3600):
    client = s3_client()
    return client.generate_presigned_url('get_object', Params={'Bucket': settings.s3_bucket, 'Key': key}, ExpiresIn=expires_in)
