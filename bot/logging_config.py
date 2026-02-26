import logging
import logging.handlers
import os
from datetime import datetime

def setup_logging(log_file: str = None, log_level: str = "INFO"):
    """
    Configure logging to file and console.
    
    Args:
        log_file: Path to log file (default: trading_bot.log)
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    
    if log_file is None:
        log_file = os.getenv('LOG_FILE', 'trading_bot.log')
    
    log_level_env = os.getenv('LOG_LEVEL', log_level).upper()
    
    # Create logs directory if it doesn't exist
    log_dir = os.path.dirname(log_file) or '.'
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Format: timestamp | level | logger_name | message
    log_format = logging.Formatter(
        fmt='%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level_env))
    
    # Console handler (INFO and above)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, log_level_env))
    console_handler.setFormatter(log_format)
    root_logger.addHandler(console_handler)
    
    # File handler (DEBUG and above - captures everything)
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(log_format)
    root_logger.addHandler(file_handler)
    
    root_logger.info(f"Logging initialized | Level: {log_level_env} | File: {log_file}")

if __name__ == "__main__":
    setup_logging()