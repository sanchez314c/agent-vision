#!/usr/bin/env python3
"""
Files API Integration for Vision Agent
Upload once, use many times - no more re-uploading content
"""
import asyncio
import base64
import mimetypes
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import structlog
from anthropic import Anthropic


logger = structlog.get_logger(__name__)


class FilesAPI:
    """Files API integration for efficient file management"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Files API client
        
        Args:
            api_key: Anthropic API key (default: from environment)
        """
        self.client = Anthropic(api_key=api_key)
        self.beta_header = "files-api-2025-04-14"
        
        logger.info("Files API initialized")
    
    async def upload_file(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Upload a file to Anthropic's secure storage
        
        Args:
            file_path: Path to file to upload
            
        Returns:
            File upload result with file_id
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
            
        try:
            # Determine MIME type
            mime_type, _ = mimetypes.guess_type(str(file_path))
            if not mime_type:
                mime_type = "application/octet-stream"
            
            # Check file size (32MB limit)
            file_size = file_path.stat().st_size
            max_size = 32 * 1024 * 1024  # 32MB
            
            if file_size > max_size:
                raise ValueError(f"File too large: {file_size} bytes (max: {max_size})")
            
            logger.info("Uploading file", 
                       path=str(file_path), 
                       size=file_size, 
                       mime_type=mime_type)
            
            # Upload file
            with open(file_path, 'rb') as f:
                response = self.client.files.create(
                    file=f,
                    purpose="user_upload"
                )
            
            result = {
                "success": True,
                "file_id": response.id,
                "filename": response.filename,
                "size": response.size_bytes,
                "mime_type": response.content_type,
                "created_at": response.created_at,
                "local_path": str(file_path)
            }
            
            logger.info("File uploaded successfully", 
                       file_id=result["file_id"],
                       filename=result["filename"])
            
            return result
            
        except Exception as e:
            logger.error("File upload failed", error=str(e), path=str(file_path))
            return {
                "success": False,
                "error": str(e),
                "local_path": str(file_path)
            }
    
    async def upload_multiple_files(self, file_paths: List[Union[str, Path]]) -> List[Dict[str, Any]]:
        """
        Upload multiple files concurrently
        
        Args:
            file_paths: List of file paths to upload
            
        Returns:
            List of upload results
        """
        tasks = [self.upload_file(path) for path in file_paths]
        return await asyncio.gather(*tasks, return_exceptions=True)
    
    async def list_files(self) -> Dict[str, Any]:
        """
        List all uploaded files
        
        Returns:
            List of file metadata
        """
        try:
            response = self.client.files.list()
            
            files = []
            for file_obj in response.data:
                files.append({
                    "file_id": file_obj.id,
                    "filename": file_obj.filename,
                    "size": file_obj.size_bytes,
                    "mime_type": file_obj.content_type,
                    "created_at": file_obj.created_at
                })
            
            return {
                "success": True,
                "files": files,
                "total_files": len(files)
            }
            
        except Exception as e:
            logger.error("List files failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_file_info(self, file_id: str) -> Dict[str, Any]:
        """
        Get metadata for a specific file
        
        Args:
            file_id: File ID to retrieve info for
            
        Returns:
            File metadata
        """
        try:
            response = self.client.files.retrieve(file_id)
            
            return {
                "success": True,
                "file_id": response.id,
                "filename": response.filename,
                "size": response.size_bytes,
                "mime_type": response.content_type,
                "created_at": response.created_at
            }
            
        except Exception as e:
            logger.error("Get file info failed", error=str(e), file_id=file_id)
            return {
                "success": False,
                "error": str(e),
                "file_id": file_id
            }
    
    async def delete_file(self, file_id: str) -> Dict[str, Any]:
        """
        Delete a file from storage
        
        Args:
            file_id: File ID to delete
            
        Returns:
            Deletion result
        """
        try:
            self.client.files.delete(file_id)
            
            logger.info("File deleted", file_id=file_id)
            
            return {
                "success": True,
                "file_id": file_id,
                "message": "File deleted successfully"
            }
            
        except Exception as e:
            logger.error("Delete file failed", error=str(e), file_id=file_id)
            return {
                "success": False,
                "error": str(e),
                "file_id": file_id
            }
    
    async def download_file(self, file_id: str, output_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Download a file created by code execution tool
        
        Args:
            file_id: File ID to download
            output_path: Where to save the downloaded file
            
        Returns:
            Download result
        """
        try:
            output_path = Path(output_path)
            
            # Get file content
            response = self.client.files.content(file_id)
            
            # Save to file
            with open(output_path, 'wb') as f:
                f.write(response.content)
            
            logger.info("File downloaded", 
                       file_id=file_id, 
                       output_path=str(output_path))
            
            return {
                "success": True,
                "file_id": file_id,
                "output_path": str(output_path),
                "size": output_path.stat().st_size
            }
            
        except Exception as e:
            logger.error("Download file failed", error=str(e), file_id=file_id)
            return {
                "success": False,
                "error": str(e),
                "file_id": file_id
            }
    
    def create_image_content_block(self, file_id: str) -> Dict[str, Any]:
        """
        Create image content block for Files API
        
        Args:
            file_id: Uploaded image file ID
            
        Returns:
            Image content block
        """
        return {
            "type": "image",
            "source": {
                "type": "file",
                "file_id": file_id
            }
        }
    
    def create_document_content_block(self, 
                                    file_id: str,
                                    title: Optional[str] = None,
                                    context: Optional[str] = None,
                                    enable_citations: bool = True) -> Dict[str, Any]:
        """
        Create document content block for Files API
        
        Args:
            file_id: Uploaded document file ID
            title: Optional document title
            context: Optional context about the document
            enable_citations: Enable citation generation
            
        Returns:
            Document content block
        """
        content_block = {
            "type": "document",
            "source": {
                "type": "file",
                "file_id": file_id
            }
        }
        
        if title:
            content_block["title"] = title
            
        if context:
            content_block["context"] = context
            
        if enable_citations:
            content_block["citations"] = {"enabled": True}
            
        return content_block
    
    def create_url_image_content_block(self, url: str) -> Dict[str, Any]:
        """
        Create image content block from URL (no upload needed)
        
        Args:
            url: Image URL
            
        Returns:
            Image content block
        """
        return {
            "type": "image",
            "source": {
                "type": "url",
                "url": url
            }
        }
    
    async def get_storage_usage(self) -> Dict[str, Any]:
        """
        Get storage usage information
        
        Returns:
            Storage usage details
        """
        try:
            files_result = await self.list_files()
            
            if not files_result["success"]:
                return files_result
            
            total_size = sum(file["size"] for file in files_result["files"])
            total_files = files_result["total_files"]
            
            # 100GB limit
            storage_limit = 100 * 1024 * 1024 * 1024  # 100GB in bytes
            usage_percent = (total_size / storage_limit) * 100
            
            return {
                "success": True,
                "total_files": total_files,
                "total_size_bytes": total_size,
                "total_size_mb": total_size / (1024 * 1024),
                "total_size_gb": total_size / (1024 * 1024 * 1024),
                "storage_limit_gb": 100,
                "usage_percent": usage_percent,
                "remaining_gb": (storage_limit - total_size) / (1024 * 1024 * 1024)
            }
            
        except Exception as e:
            logger.error("Get storage usage failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }


# Convenience functions
async def upload_image(file_path: Union[str, Path], api_key: Optional[str] = None) -> str:
    """
    Quick function to upload an image and return file_id
    
    Args:
        file_path: Path to image file
        api_key: API key (optional)
        
    Returns:
        File ID for use in content blocks
    """
    files_api = FilesAPI(api_key)
    result = await files_api.upload_file(file_path)
    
    if result["success"]:
        return result["file_id"]
    else:
        raise RuntimeError(f"Image upload failed: {result['error']}")

async def upload_document(file_path: Union[str, Path], api_key: Optional[str] = None) -> str:
    """
    Quick function to upload a document and return file_id
    
    Args:
        file_path: Path to document file (PDF, text, etc.)
        api_key: API key (optional)
        
    Returns:
        File ID for use in content blocks
    """
    files_api = FilesAPI(api_key)
    result = await files_api.upload_file(file_path)
    
    if result["success"]:
        return result["file_id"]
    else:
        raise RuntimeError(f"Document upload failed: {result['error']}")