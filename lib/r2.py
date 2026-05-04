import os
import boto3
from dotenv import load_dotenv

load_dotenv()

r2 = boto3.client(
    "s3",
    endpoint_url=os.getenv("R2_PUBLIC_URL"),
    aws_access_key_id=os.getenv("R2_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("R2_SECRET_ACCESS_KEY"),
    region_name="auto",
)

def download_file(file_path: str, local_path: str):
    r2.download_file(os.getenv("R2_BUCKET_NAME"), file_path, local_path)

def delete_file(file_path: str):
    r2.delete_object(Bucket=os.getenv("R2_BUCKET_NAME"), Key=file_path)