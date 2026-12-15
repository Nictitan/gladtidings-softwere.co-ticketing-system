"""File storage service using Cloudflare R2 (S3-compatible)."""
import os
import logging
import uuid
from datetime import datetime, timedelta
from typing import Optional, BinaryIO, List, Dict, Any
from dataclasses import dataclass

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


@dataclass
class PresignedUpload:
    """Presigned URL for direct client upload."""
    upload_url: str
    fields: Dict[str, str]
    key: str
    expires_at: datetime


@dataclass
class PresignedDownload:
    """Presigned URL for file download."""
    download_url: str
    expires_at: datetime


@dataclass
class FileMetadata:
    """File metadata from R2."""
    key: str
    size_bytes: int
    content_type: str
    last_modified: datetime
    etag: str


class R2StorageService:
    """Cloudflare R2 storage service for file attachments."""
    
    def __init__(self):
        self.account_id = settings.R2_ACCOUNT_ID
        self.access_key_id = settings.R2_ACCESS_KEY_ID
        self.secret_access_key = settings.R2_SECRET_ACCESS_KEY
        self.bucket_name = settings.R2_BUCKET_NAME
        self.public_url = settings.R2_PUBLIC_URL
        self._client = None
    
    @property
    def client(self):
        """Lazy-initialize boto3 client."""
        if self._client is None:
            if not all([self.account_id, self.access_key_id, self.secret_access_key, self.bucket_name]):
                raise ValueError("R2 configuration incomplete. Check R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET_NAME")
            
            endpoint_url = f"https://{self.account_id}.r2.cloudflarestorage.com"
            
            self._client = boto3.client(
                "s3",
                endpoint_url=endpoint_url,
                aws_access_key_id=self.access_key_id,
                aws_secret_access_key=self.secret_access_key,
                config=Config(
                    signature_version="s3v4",
                    retries={"max_attempts": 3},
                ),
                region_name="auto",
            )
        return self._client
    
    def _generate_key(self, filename: str, prefix: str = "attachments") -> str:
        """Generate a unique object key."""
        ext = os.path.splitext(filename)[1].lower()
        unique_id = uuid.uuid4().hex[:12]
        date_prefix = datetime.now().strftime("%Y/%m/%d")
        return f"{prefix}/{date_prefix}/{unique_id}{ext}"
    
    async def create_presigned_upload(
        self,
        filename: str,
        content_type: str,
        max_size_mb: int = 10,
        prefix: str = "attachments",
        expires_in: int = 3600,  # 1 hour
    ) -> PresignedUpload:
        """Create a presigned POST URL for direct browser upload."""
        key = self._generate_key(filename, prefix)
        
        # Conditions for the upload
        conditions = [
            {"bucket": self.bucket_name},
            ["starts-with", "$key", key],
            {"Content-Type": content_type},
            ["content-length-range", 1, max_size_mb * 1024 * 1024],
        ]
        
        fields = {
            "Content-Type": content_type,
            "key": key,
        }
        
        try:
            post_data = self.client.generate_presigned_post(
                Bucket=self.bucket_name,
                Key=key,
                Fields=fields,
                Conditions=conditions,
                ExpiresIn=expires_in,
            )
            
            return PresignedUpload(
                upload_url=post_data["url"],
                fields=post_data["fields"],
                key=key,
                expires_at=datetime.now() + timedelta(seconds=expires_in),
            )
        except ClientError as e:
            logger.error(f"Failed to create presigned upload: {e}")
            raise
    
    async def create_presigned_download(
        self,
        key: str,
        filename: Optional[str] = None,
        expires_in: int = 3600,  # 1 hour
    ) -> PresignedDownload:
        """Create a presigned GET URL for file download."""
        params = {"Bucket": self.bucket_name, "Key": key}
        
        if filename:
            params["ResponseContentDisposition"] = f'attachment; filename="{filename}"'
        
        try:
            url = self.client.generate_presigned_url(
                "get_object",
                Params=params,
                ExpiresIn=expires_in,
            )
            
            return PresignedDownload(
                download_url=url,
                expires_at=datetime.now() + timedelta(seconds=expires_in),
            )
        except ClientError as e:
            logger.error(f"Failed to create presigned download: {e}")
            raise
    
    async def get_public_url(self, key: str) -> str:
        """Get public URL for a file (if bucket is public)."""
        if self.public_url:
            return f"{self.public_url.rstrip('/')}/{key}"
        # Fallback to presigned URL with long expiry
        download = await self.create_presigned_download(key, expires_in=604800)  # 7 days
        return download.download_url
    
    async def upload_file(
        self,
        file_obj: BinaryIO,
        key: str,
        content_type: str,
    ) -> Dict[str, Any]:
        """Upload file directly (server-side)."""
        try:
            response = self.client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=file_obj,
                ContentType=content_type,
            )
            return {
                "success": True,
                "key": key,
                "etag": response.get("ETag", "").strip('"'),
                "size_bytes": file_obj.tell() if hasattr(file_obj, 'tell') else 0,
            }
        except ClientError as e:
            logger.error(f"Failed to upload file: {e}")
            return {"success": False, "error": str(e)}
    
    async def delete_file(self, key: str) -> bool:
        """Delete a file from R2."""
        try:
            self.client.delete_object(Bucket=self.bucket_name, Key=key)
            return True
        except ClientError as e:
            logger.error(f"Failed to delete file: {e}")
            return False
    
    async def delete_files(self, keys: List[str]) -> Dict[str, bool]:
        """Delete multiple files."""
        results = {}
        for key in keys:
            results[key] = await self.delete_file(key)
        return results
    
    async def get_file_metadata(self, key: str) -> Optional[FileMetadata]:
        """Get file metadata."""
        try:
            response = self.client.head_object(Bucket=self.bucket_name, Key=key)
            return FileMetadata(
                key=key,
                size_bytes=response["ContentLength"],
                content_type=response.get("ContentType", "application/octet-stream"),
                last_modified=response["LastModified"],
                etag=response.get("ETag", "").strip('"'),
            )
        except ClientError as e:
            if e.response["Error"]["Code"] == "404":
                return None
            logger.error(f"Failed to get file metadata: {e}")
            raise
    
    async def list_files(self, prefix: str = "attachments/", max_keys: int = 1000) -> List[FileMetadata]:
        """List files with prefix."""
        try:
            response = self.client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix,
                MaxKeys=max_keys,
            )
            
            files = []
            for obj in response.get("Contents", []):
                files.append(FileMetadata(
                    key=obj["Key"],
                    size_bytes=obj["Size"],
                    content_type="application/octet-stream",  # Not in list response
                    last_modified=obj["LastModified"],
                    etag=obj.get("ETag", "").strip('"'),
                ))
            return files
        except ClientError as e:
            logger.error(f"Failed to list files: {e}")
            raise
    
    async def copy_file(self, source_key: str, dest_key: str) -> bool:
        """Copy a file within the bucket."""
        try:
            self.client.copy_object(
                Bucket=self.bucket_name,
                CopySource={"Bucket": self.bucket_name, "Key": source_key},
                Key=dest_key,
            )
            return True
        except ClientError as e:
            logger.error(f"Failed to copy file: {e}")
            return False


# Global storage service instance
storage_service = R2StorageService()


# --- High-level functions for ticket attachments ---

async def create_attachment_upload_url(
    filename: str,
    content_type: str,
    max_size_mb: int = 10,
    ticket_id: Optional[int] = None,
) -> PresignedUpload:
    """Create presigned upload URL for ticket attachment."""
    prefix = f"tickets/{ticket_id}" if ticket_id else "attachments"
    return await storage_service.create_presigned_upload(
        filename=filename,
        content_type=content_type,
        max_size_mb=max_size_mb,
        prefix=prefix,
    )


async def create_attachment_download_url(
    key: str,
    filename: str,
) -> PresignedDownload:
    """Create presigned download URL for ticket attachment."""
    return await storage_service.create_presigned_download(key=key, filename=filename)


async def get_attachment_public_url(key: str) -> str:
    """Get public URL for attachment."""
    return await storage_service.get_public_url(key)


async def delete_attachment(key: str) -> bool:
    """Delete attachment from R2."""
    return await storage_service.delete_file(key)
