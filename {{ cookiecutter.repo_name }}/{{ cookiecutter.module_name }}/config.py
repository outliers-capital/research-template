import os
from pathlib import Path

from dotenv import load_dotenv
from loguru import logger

# Searches for .env upward from this folder. Must run before quant.config is imported, because
# it reads OUTLIERS_DATA_DIR on import.
load_dotenv()

from quant.config import DATA_CACHE_DIR

# Paths
PROJ_ROOT = Path(__file__).resolve().parents[1]
logger.info(f"PROJ_ROOT path is: {PROJ_ROOT}")

# Checkout of quant (see [tool.uv.sources] in pyproject.toml)
QUANT_ROOT = (PROJ_ROOT / "{{ cookiecutter.__repos }}" / "quant").resolve()

# Names the raw data folder
PROJECT_NAME = "{{ cookiecutter.__slug }}"

# Raw (cached) data lives outside the repo, following the quant convention:
# ~/Documents/Outliers/data/<research-project>
# (the root can be moved with the OUTLIERS_DATA_DIR environment variable).
RAW_DATA_DIR = DATA_CACHE_DIR / PROJECT_NAME

# Intermediate and processed data stay inside the repo (git-ignored).
DATA_DIR = PROJ_ROOT / "data"
INTERMEDIATE_DATA_DIR = DATA_DIR / "intermediate"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# One folder per study, with its experiments: studies/<study>/experiments/NNN-short-name/
STUDIES_DIR = PROJ_ROOT / "studies"

# If tqdm is installed, configure loguru with tqdm.write
# https://github.com/Delgan/loguru/issues/135
try:
    from tqdm import tqdm

    logger.remove(0)
    logger.add(lambda msg: tqdm.write(msg, end=""), colorize=True)
except ModuleNotFoundError:
    pass

if not os.environ.get("MONGODB_URI"):
    env_file = PROJ_ROOT{% if cookiecutter.placement == 'embedded' %}.parent{% endif %} / ".env"
    logger.warning(f"MONGODB_URI is not set. Add it to {env_file} to read from MongoDB.")
