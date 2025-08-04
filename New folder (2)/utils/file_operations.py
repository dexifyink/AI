"""
Utility functions for file operations.
"""

import os
import shutil
import json
import csv
import yaml
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Union, Dict, List, Any, Optional
import mimetypes
import PyPDF2
import pandas as pd
from utils.logger import setup_logger
from utils.file_detector import get_file_type, get_file_category, is_binary_file

# Set up logger
logger = setup_logger("file_operations")

# Try to import python-docx, with fallback
try:
    from docx import Document as DocxDocument
    DOCX_AVAILABLE = True
except ImportError:
    logger.warning("python-docx not available. DOCX file support will be limited.")
    DOCX_AVAILABLE = False

def read_file(file_path: Union[str, Path]) -> str:
    """
    Read the contents of a file.
    
    Args:
        file_path (Union[str, Path]): Path to the file.
        
    Returns:
        str: The contents of the file.
    """
    file_path = Path(file_path)
    try:
        # Check if file exists
        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            return ""
        
        # Get file type
        file_type = get_file_type(file_path)
        
        # Handle different file types
        if "text/" in file_type or file_path.suffix in ['.md', '.py', '.js', '.html', '.css', '.json', '.csv', '.xml', '.yaml', '.yml']:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        
        elif "application/pdf" in file_type or file_path.suffix == '.pdf':
            return extract_text_from_pdf(file_path)
        
        elif "application/vnd.openxmlformats-officedocument.wordprocessingml.document" in file_type or file_path.suffix == '.docx':
            return extract_text_from_docx(file_path)
        
        else:
            logger.warning(f"Unsupported file type for reading: {file_type}")
            return f"[File type {file_type} not supported for reading]"
            
    except Exception as e:
        logger.error(f"Error reading file {file_path}: {e}")
        return f"[Error reading file: {str(e)}]"

def write_file(file_path: Union[str, Path], content: str, mode: str = 'w') -> bool:
    """
    Write content to a file.
    
    Args:
        file_path (Union[str, Path]): Path to the file.
        content (str): Content to write.
        mode (str, optional): File opening mode. Defaults to 'w'.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    file_path = Path(file_path)
    try:
        # Create directory if it doesn't exist
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, mode, encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"Successfully wrote to file: {file_path}")
        return True
    except Exception as e:
        logger.error(f"Error writing to file {file_path}: {e}")
        return False

def append_to_file(file_path: Union[str, Path], content: str) -> bool:
    """
    Append content to a file.
    
    Args:
        file_path (Union[str, Path]): Path to the file.
        content (str): Content to append.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    return write_file(file_path, content, mode='a')

def delete_file(file_path: Union[str, Path]) -> bool:
    """
    Delete a file.
    
    Args:
        file_path (Union[str, Path]): Path to the file.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    file_path = Path(file_path)
    try:
        if file_path.exists():
            os.remove(file_path)
            logger.info(f"Successfully deleted file: {file_path}")
            return True
        else:
            logger.warning(f"File not found for deletion: {file_path}")
            return False
    except Exception as e:
        logger.error(f"Error deleting file {file_path}: {e}")
        return False

def list_files(directory: Union[str, Path], pattern: str = "*") -> List[Path]:
    """
    List files in a directory matching a pattern.
    
    Args:
        directory (Union[str, Path]): Directory path.
        pattern (str, optional): Glob pattern for matching files. Defaults to "*".
        
    Returns:
        List[Path]: List of file paths.
    """
    directory = Path(directory)
    try:
        if not directory.exists():
            logger.warning(f"Directory not found: {directory}")
            return []
        
        files = list(directory.glob(pattern))
        return files
    except Exception as e:
        logger.error(f"Error listing files in {directory}: {e}")
        return []

def extract_text_from_pdf(file_path: Union[str, Path]) -> str:
    """
    Extract text from a PDF file.
    
    Args:
        file_path (Union[str, Path]): Path to the PDF file.
        
    Returns:
        str: Extracted text.
    """
    try:
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page_num in range(len(pdf_reader.pages)):
                text += pdf_reader.pages[page_num].extract_text() + "\n"
        return text
    except Exception as e:
        logger.error(f"Error extracting text from PDF {file_path}: {e}")
        return f"[Error extracting text from PDF: {str(e)}]"

def extract_text_from_docx(file_path: Union[str, Path]) -> str:
    """
    Extract text from a DOCX file.
    
    Args:
        file_path (Union[str, Path]): Path to the DOCX file.
        
    Returns:
        str: Extracted text.
    """
    if not DOCX_AVAILABLE:
        return f"[DOCX support not available. Please install python-docx package.]"
    
    try:
        doc = DocxDocument(file_path)
        text = ""
        for para in doc.paragraphs:
            text += para.text + "\n"
        return text
    except Exception as e:
        logger.error(f"Error extracting text from DOCX {file_path}: {e}")
        return f"[Error extracting text from DOCX: {str(e)}]"

def read_json(file_path: Union[str, Path]) -> Dict:
    """
    Read a JSON file.
    
    Args:
        file_path (Union[str, Path]): Path to the JSON file.
        
    Returns:
        Dict: JSON data as a dictionary.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except Exception as e:
        logger.error(f"Error reading JSON file {file_path}: {e}")
        return {}

def write_json(file_path: Union[str, Path], data: Dict, indent: int = 4) -> bool:
    """
    Write data to a JSON file.
    
    Args:
        file_path (Union[str, Path]): Path to the JSON file.
        data (Dict): Data to write.
        indent (int, optional): JSON indentation. Defaults to 4.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=indent)
        return True
    except Exception as e:
        logger.error(f"Error writing JSON file {file_path}: {e}")
        return False

def read_csv(file_path: Union[str, Path]) -> List[Dict]:
    """
    Read a CSV file.
    
    Args:
        file_path (Union[str, Path]): Path to the CSV file.
        
    Returns:
        List[Dict]: CSV data as a list of dictionaries.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            data = [row for row in reader]
        return data
    except Exception as e:
        logger.error(f"Error reading CSV file {file_path}: {e}")
        return []

def write_csv(file_path: Union[str, Path], data: List[Dict], fieldnames: Optional[List[str]] = None) -> bool:
    """
    Write data to a CSV file.
    
    Args:
        file_path (Union[str, Path]): Path to the CSV file.
        data (List[Dict]): Data to write.
        fieldnames (Optional[List[str]], optional): Column names. Defaults to None.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        if not fieldnames and data:
            fieldnames = list(data[0].keys())
        
        with open(file_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
        return True
    except Exception as e:
        logger.error(f"Error writing CSV file {file_path}: {e}")
        return False

def read_yaml(file_path: Union[str, Path]) -> Dict:
    """
    Read a YAML file.
    
    Args:
        file_path (Union[str, Path]): Path to the YAML file.
        
    Returns:
        Dict: YAML data as a dictionary.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        return data
    except Exception as e:
        logger.error(f"Error reading YAML file {file_path}: {e}")
        return {}

def write_yaml(file_path: Union[str, Path], data: Dict) -> bool:
    """
    Write data to a YAML file.
    
    Args:
        file_path (Union[str, Path]): Path to the YAML file.
        data (Dict): Data to write.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, default_flow_style=False)
        return True
    except Exception as e:
        logger.error(f"Error writing YAML file {file_path}: {e}")
        return False

def read_xml(file_path: Union[str, Path]) -> ET.Element:
    """
    Read an XML file.
    
    Args:
        file_path (Union[str, Path]): Path to the XML file.
        
    Returns:
        ET.Element: XML root element.
    """
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        return root
    except Exception as e:
        logger.error(f"Error reading XML file {file_path}: {e}")
        return None

def write_xml(file_path: Union[str, Path], root: ET.Element) -> bool:
    """
    Write XML data to a file.
    
    Args:
        file_path (Union[str, Path]): Path to the XML file.
        root (ET.Element): XML root element.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        tree = ET.ElementTree(root)
        tree.write(file_path, encoding='utf-8', xml_declaration=True)
        return True
    except Exception as e:
        logger.error(f"Error writing XML file {file_path}: {e}")
        return False

def read_excel(file_path: Union[str, Path], sheet_name: Optional[str] = None) -> pd.DataFrame:
    """
    Read an Excel file.
    
    Args:
        file_path (Union[str, Path]): Path to the Excel file.
        sheet_name (Optional[str], optional): Sheet name. Defaults to None.
        
    Returns:
        pd.DataFrame: Excel data as a DataFrame.
    """
    try:
        if sheet_name:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
        else:
            df = pd.read_excel(file_path)
        return df
    except Exception as e:
        logger.error(f"Error reading Excel file {file_path}: {e}")
        return pd.DataFrame()

def write_excel(file_path: Union[str, Path], data: pd.DataFrame, sheet_name: str = "Sheet1") -> bool:
    """
    Write data to an Excel file.
    
    Args:
        file_path (Union[str, Path]): Path to the Excel file.
        data (pd.DataFrame): Data to write.
        sheet_name (str, optional): Sheet name. Defaults to "Sheet1".
        
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        data.to_excel(file_path, sheet_name=sheet_name, index=False)
        return True
    except Exception as e:
        logger.error(f"Error writing Excel file {file_path}: {e}")
        return False

def create_directory(directory: Union[str, Path]) -> bool:
    """
    Create a directory if it doesn't exist.
    
    Args:
        directory (Union[str, Path]): Directory path.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    directory = Path(directory)
    try:
        directory.mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"Error creating directory {directory}: {e}")
        return False

def delete_directory(directory: Union[str, Path], recursive: bool = False) -> bool:
    """
    Delete a directory.
    
    Args:
        directory (Union[str, Path]): Directory path.
        recursive (bool, optional): Whether to delete recursively. Defaults to False.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    directory = Path(directory)
    try:
        if not directory.exists():
            logger.warning(f"Directory not found for deletion: {directory}")
            return False
        
        if recursive:
            shutil.rmtree(directory)
        else:
            os.rmdir(directory)
        
        logger.info(f"Successfully deleted directory: {directory}")
        return True
    except Exception as e:
        logger.error(f"Error deleting directory {directory}: {e}")
        return False

def copy_file(source: Union[str, Path], destination: Union[str, Path]) -> bool:
    """
    Copy a file from source to destination.
    
    Args:
        source (Union[str, Path]): Source file path.
        destination (Union[str, Path]): Destination file path.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    source = Path(source)
    destination = Path(destination)
    try:
        if not source.exists():
            logger.warning(f"Source file not found for copying: {source}")
            return False
        
        # Create destination directory if it doesn't exist
        destination.parent.mkdir(parents=True, exist_ok=True)
        
        shutil.copy2(source, destination)
        logger.info(f"Successfully copied file from {source} to {destination}")
        return True
    except Exception as e:
        logger.error(f"Error copying file from {source} to {destination}: {e}")
        return False

def move_file(source: Union[str, Path], destination: Union[str, Path]) -> bool:
    """
    Move a file from source to destination.
    
    Args:
        source (Union[str, Path]): Source file path.
        destination (Union[str, Path]): Destination file path.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    source = Path(source)
    destination = Path(destination)
    try:
        if not source.exists():
            logger.warning(f"Source file not found for moving: {source}")
            return False
        
        # Create destination directory if it doesn't exist
        destination.parent.mkdir(parents=True, exist_ok=True)
        
        shutil.move(source, destination)
        logger.info(f"Successfully moved file from {source} to {destination}")
        return True
    except Exception as e:
        logger.error(f"Error moving file from {source} to {destination}: {e}")
        return False