import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from app.config import settings
from app.utils.request_context import request_id_var

class ContextFilter(logging.Filter):

    def filter(self, record):
        record.request_id = request_id_var.get()

        if not hasattr(record, "book_id"):
            record.book_id = "-"

        return True


# Création du dossier si nécessaire
log_path = Path(settings.log_file_path)
log_path.parent.mkdir(parents=True, exist_ok=True)

# Création du logger
logger = logging.getLogger("bookshelf")
logger.setLevel(logging.INFO)

# Écriture dans le fichier
file_handler = RotatingFileHandler(
    filename= log_path,
    maxBytes=2 * 1024,
    backupCount=3,
    encoding="utf-8"
)

file_handler.addFilter(ContextFilter())

# Format des messages
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(name)s | request_id=%(request_id)s | book_id=%(book_id)s | %(message)s"
)

file_handler.setFormatter(formatter)

# Association du handler au logger
if not logger.handlers:
    logger.addHandler(file_handler)

logger.propagate = False