from app.core.logger import get_logger

logger = get_logger(__name__)

logger.debug("Debug message")
logger.info("BankTest AI logger initialized")
logger.warning("This is a warning")
logger.error("This is an error")
logger.critical("Critical issue detected")