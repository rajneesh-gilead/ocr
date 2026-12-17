import logging
import sys
from pathlib import Path
from config.settings import LOGGING

def setup_logger(name: str = "pdf_extractor"):
    """Setup logger with file and console handlers."""
    logger = logging.getLogger(name)
    logger.setLevel(LOGGING["level"])
    
    log_file = LOGGING["file"]
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    formatter = logging.Formatter(LOGGING["format"])
    
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(LOGGING["level"])
    file_handler.setFormatter(formatter)
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(LOGGING["level"])
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logger()
