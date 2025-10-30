"""
Logging configuration using loguru
"""
from loguru import logger
import sys
from app.config import settings


def setup_logger():
    """Configure logger with appropriate settings"""

    # Remove default logger
    logger.remove()

    # Add console logger
    logger.add(
        sys.stdout,
        colorize=True,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level=settings.LOG_LEVEL
    )

    # Add file logger
    logger.add(
        "logs/app_{time:YYYY-MM-DD}.log",
        rotation="00:00",  # Rotate daily
        retention="7 days",  # Keep logs for 7 days
        compression="zip",  # Compress old logs
        level=settings.LOG_LEVEL
    )

    return logger


# Initialize logger
app_logger = setup_logger()