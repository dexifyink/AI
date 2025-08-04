"""
Utility for detecting and handling different file types.
"""

import os
import mimetypes
from pathlib import Path
from typing import Dict, Any, List, Optional, Union, Tuple
from utils.logger import setup_logger

# Set up logger
logger = setup_logger("file_detector")

# Initialize mimetypes
mimetypes.init()

def get_file_type(file_path: Union[str, Path]) -> str:
    """
    Determine the MIME type of a file.
    
    Args:
        file_path (Union[str, Path]): Path to the file.
        
    Returns:
        str: MIME type of the file.
    """
    try:
        file_path = str(file_path)
        # First try using mimetypes
        mime_type, _ = mimetypes.guess_type(file_path)
        
        if mime_type:
            logger.debug(f"File type for {file_path}: {mime_type}")
            return mime_type
        
        # Fallback to extension-based detection
        extension = os.path.splitext(file_path)[1].lower()
        
        # Common MIME types
        extension_to_mime = {
            '.txt': 'text/plain',
            '.md': 'text/markdown',
            '.csv': 'text/csv',
            '.json': 'application/json',
            '.yaml': 'application/yaml',
            '.yml': 'application/yaml',
            '.xml': 'application/xml',
            '.html': 'text/html',
            '.css': 'text/css',
            '.js': 'application/javascript',
            '.py': 'text/x-python',
            '.java': 'text/x-java',
            '.c': 'text/x-c',
            '.cpp': 'text/x-c++',
            '.h': 'text/x-c',
            '.sh': 'application/x-sh',
            '.bat': 'application/x-bat',
            '.pdf': 'application/pdf',
            '.doc': 'application/msword',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.ppt': 'application/vnd.ms-powerpoint',
            '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
            '.xls': 'application/vnd.ms-excel',
            '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.bmp': 'image/bmp',
            '.svg': 'image/svg+xml',
            '.webp': 'image/webp',
            '.mp3': 'audio/mpeg',
            '.wav': 'audio/wav',
            '.ogg': 'audio/ogg',
            '.flac': 'audio/flac',
            '.m4a': 'audio/m4a',
            '.mp4': 'video/mp4',
            '.avi': 'video/x-msvideo',
            '.mov': 'video/quicktime',
            '.wmv': 'video/x-ms-wmv',
            '.mkv': 'video/x-matroska',
            '.webm': 'video/webm',
            '.zip': 'application/zip',
            '.tar': 'application/x-tar',
            '.gz': 'application/gzip',
            '.rar': 'application/vnd.rar',
            '.7z': 'application/x-7z-compressed'
        }
        
        mime_type = extension_to_mime.get(extension, 'application/octet-stream')
        logger.debug(f"File type for {file_path} (by extension): {mime_type}")
        return mime_type
        
    except Exception as e:
        logger.error(f"Error determining file type for {file_path}: {e}")
        return "unknown/unknown"

def get_file_category(file_path: Union[str, Path]) -> str:
    """
    Determine the category of a file based on its MIME type or extension.
    
    Args:
        file_path (Union[str, Path]): Path to the file.
        
    Returns:
        str: Category of the file (text, image, audio, video, document, archive, other).
    """
    try:
        file_path = Path(file_path)
        mime_type = get_file_type(file_path)
        extension = file_path.suffix.lower()
        
        # Text files
        if mime_type.startswith("text/") or extension in ['.txt', '.md', '.csv', '.json', '.yaml', '.yml', '.xml', '.html', '.css', '.js', '.py', '.java', '.c', '.cpp', '.h', '.sh', '.bat']:
            return "text"
        
        # Image files
        elif mime_type.startswith("image/") or extension in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp']:
            return "image"
        
        # Audio files
        elif mime_type.startswith("audio/") or extension in ['.mp3', '.wav', '.ogg', '.flac', '.m4a']:
            return "audio"
        
        # Video files
        elif mime_type.startswith("video/") or extension in ['.mp4', '.avi', '.mov', '.wmv', '.mkv', '.webm']:
            return "video"
        
        # Document files
        elif mime_type.startswith("application/pdf") or mime_type.startswith("application/vnd.openxmlformats-officedocument") or extension in ['.pdf', '.doc', '.docx', '.ppt', '.pptx', '.xls', '.xlsx', '.odt', '.ods', '.odp']:
            return "document"
        
        # Archive files
        elif mime_type.startswith("application/zip") or mime_type.startswith("application/x-tar") or extension in ['.zip', '.tar', '.gz', '.rar', '.7z']:
            return "archive"
        
        # Other files
        else:
            return "other"
    
    except Exception as e:
        logger.error(f"Error determining file category for {file_path}: {e}")
        return "unknown"

def is_binary_file(file_path: Union[str, Path]) -> bool:
    """
    Check if a file is binary.
    
    Args:
        file_path (Union[str, Path]): Path to the file.
        
    Returns:
        bool: True if the file is binary, False otherwise.
    """
    try:
        category = get_file_category(file_path)
        return category not in ["text", "unknown"]
    except Exception as e:
        logger.error(f"Error checking if file is binary for {file_path}: {e}")
        return False

def get_file_info(file_path: Union[str, Path]) -> Dict[str, Any]:
    """
    Get information about a file.
    
    Args:
        file_path (Union[str, Path]): Path to the file.
        
    Returns:
        Dict[str, Any]: Dictionary with file information.
    """
    try:
        file_path = Path(file_path)
        
        if not file_path.exists():
            return {
                "exists": False,
                "error": "File not found"
            }
        
        mime_type = get_file_type(file_path)
        category = get_file_category(file_path)
        stat = file_path.stat()
        
        return {
            "exists": True,
            "name": file_path.name,
            "path": str(file_path),
            "size": stat.st_size,
            "size_human": format_size(stat.st_size),
            "mime_type": mime_type,
            "category": category,
            "extension": file_path.suffix,
            "is_binary": is_binary_file(file_path),
            "modified_time": stat.st_mtime,
            "created_time": stat.st_ctime
        }
    
    except Exception as e:
        logger.error(f"Error getting file info for {file_path}: {e}")
        return {
            "exists": False,
            "error": str(e)
        }

def format_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes (int): Size in bytes.
        
    Returns:
        str: Human-readable size.
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    
    size_kb = size_bytes / 1024
    if size_kb < 1024:
        return f"{size_kb:.2f} KB"
    
    size_mb = size_kb / 1024
    if size_mb < 1024:
        return f"{size_mb:.2f} MB"
    
    size_gb = size_mb / 1024
    return f"{size_gb:.2f} GB"

def get_supported_extensions() -> Dict[str, List[str]]:
    """
    Get a dictionary of supported file extensions by category.
    
    Returns:
        Dict[str, List[str]]: Dictionary with categories and supported extensions.
    """
    return {
        "text": ['.txt', '.md', '.csv', '.json', '.yaml', '.yml', '.xml', '.html', '.css', '.js', '.py', '.java', '.c', '.cpp', '.h', '.sh', '.bat'],
        "image": ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp'],
        "audio": ['.mp3', '.wav', '.ogg', '.flac', '.m4a'],
        "video": ['.mp4', '.avi', '.mov', '.wmv', '.mkv', '.webm'],
        "document": ['.pdf', '.doc', '.docx', '.ppt', '.pptx', '.xls', '.xlsx', '.odt', '.ods', '.odp'],
        "archive": ['.zip', '.tar', '.gz', '.rar', '.7z']
    }

def is_extension_supported(extension: str) -> bool:
    """
    Check if a file extension is supported.
    
    Args:
        extension (str): File extension (with or without leading dot).
        
    Returns:
        bool: True if the extension is supported, False otherwise.
    """
    if not extension.startswith('.'):
        extension = f".{extension}"
    
    extension = extension.lower()
    supported_extensions = get_supported_extensions()
    
    for category, extensions in supported_extensions.items():
        if extension in extensions:
            return True
    
    return False

def get_category_for_extension(extension: str) -> str:
    """
    Get the category for a file extension.
    
    Args:
        extension (str): File extension (with or without leading dot).
        
    Returns:
        str: Category of the file extension.
    """
    if not extension.startswith('.'):
        extension = f".{extension}"
    
    extension = extension.lower()
    supported_extensions = get_supported_extensions()
    
    for category, extensions in supported_extensions.items():
        if extension in extensions:
            return category
    
    return "unknown"

def suggest_handler_for_file(file_path: Union[str, Path]) -> str:
    """
    Suggest a handler for a file based on its type.
    
    Args:
        file_path (Union[str, Path]): Path to the file.
        
    Returns:
        str: Suggested handler for the file.
    """
    try:
        category = get_file_category(file_path)
        
        handlers = {
            "text": "Text editor or viewer",
            "image": "Image viewer",
            "audio": "Audio player",
            "video": "Video player",
            "document": "Document viewer",
            "archive": "Archive extractor",
            "other": "Unknown handler",
            "unknown": "Unknown handler"
        }
        
        return handlers.get(category, "Unknown handler")
    
    except Exception as e:
        logger.error(f"Error suggesting handler for {file_path}: {e}")
        return "Unknown handler"