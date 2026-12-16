import os
from pathlib import Path


def resolve_data_dir() -> Path:
    data_dir = os.getenv('MMM_DATA_DIR')
    if not data_dir or data_dir.strip() == '':
        raise RuntimeError('MMM_DATA_DIR environment variable is missing or blank.')
    return Path(data_dir)
