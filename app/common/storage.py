"""Object storage utilities for MinIO/S3"""

from datetime import timedelta
from io import BytesIO
from typing import BinaryIO

from minio import Minio
from minio.error import S3Error

from app.settings import get_settings

settings = get_settings()


class StorageClient:
    """Client for interacting with MinIO/S3 object storage"""
    
    def __init__(self) -> None:
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
        )
        self.bucket_name = settings.MINIO_BUCKET_NAME
        self._ensure_bucket_exists()
    
    def _ensure_bucket_exists(self) -> None:
        """Ensure the default bucket exists"""
        try:
            if not self.client.bucket_exists(self.bucket_name):
                self.client.make_bucket(self.bucket_name)
        except S3Error as e:
            print(f"Error ensuring bucket exists: {e}")
    
    async def upload_file(
        self,
        file_data: BinaryIO | bytes,
        object_name: str,
        content_type: str = "application/octet-stream",
    ) -> str:
        """Upload a file to object storage"""
        try:
            # Convert bytes to BytesIO if needed
            if isinstance(file_data, bytes):
                file_data = BytesIO(file_data)
            
            # Get file size
            file_data.seek(0, 2)  # Seek to end
            file_size = file_data.tell()
            file_data.seek(0)  # Seek back to start
            
            # Upload file
            self.client.put_object(
                self.bucket_name,
                object_name,
                file_data,
                file_size,
                content_type=content_type,
            )
            
            return f"{self.bucket_name}/{object_name}"
        except S3Error as e:
            raise Exception(f"Error uploading file: {e}")
    
    async def download_file(self, object_name: str) -> bytes:
        """Download a file from object storage"""
        try:
            response = self.client.get_object(self.bucket_name, object_name)
            data = response.read()
            response.close()
            response.release_conn()
            return data
        except S3Error as e:
            raise Exception(f"Error downloading file: {e}")
    
    async def delete_file(self, object_name: str) -> None:
        """Delete a file from object storage"""
        try:
            self.client.remove_object(self.bucket_name, object_name)
        except S3Error as e:
            raise Exception(f"Error deleting file: {e}")
    
    async def get_presigned_url(self, object_name: str, expires_seconds: int = 3600) -> str:
        """Get a presigned URL for temporary access to a file"""
        try:
            url = self.client.presigned_get_object(
                self.bucket_name,
                object_name,
                expires=timedelta(seconds=expires_seconds),
            )
            return url
        except S3Error as e:
            raise Exception(f"Error generating presigned URL: {e}")


# Global storage client instance
_storage_client: StorageClient | None = None


def get_storage_client() -> StorageClient:
    """Get or create storage client instance"""
    global _storage_client
    if _storage_client is None:
        _storage_client = StorageClient()
    return _storage_client

