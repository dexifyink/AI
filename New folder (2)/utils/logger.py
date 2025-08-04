"""
Logger utility for the chatbot.
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
from config.config import LOG_LEVEL, LOG_FORMAT, LOGS_DIR

def setup_logger(name):
    """
    Set up and configure a logger with the given name.
    
    Args:
        name (str): The name of the logger.
        
    Returns:
        logging.Logger: The configured logger.
    """
    # Create logs directory if it doesn't exist
    LOGS_DIR.mkdir(exist_ok=True)
    
    # Create log file with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = LOGS_DIR / f"{name}_{timestamp}.log"
    
    # Configure logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, LOG_LEVEL))
    
    # Create handlers
    file_handler = logging.FileHandler(log_file)
    console_handler = logging.StreamHandler(sys.stdout)
    
    # Set log level for handlers
    file_handler.setLevel(getattr(logging, LOG_LEVEL))
    console_handler.setLevel(getattr(logging, LOG_LEVEL))
    
    # Create formatter
    formatter = logging.Formatter(LOG_FORMAT)
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger