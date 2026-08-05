from loguru import logger

logger.add(
    "logs/krios.log",
    rotation="5 MB",
    retention="7 days",
    level="INFO",
)

def get_logger():
    return logger