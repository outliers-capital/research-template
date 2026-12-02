from pathlib import Path

from loguru import logger

# Importing quant.config also loads the project's .env (MONGODB_URI, OUTLIERS_DATA_DIR)
from quant.config import DATA_CACHE_DIR

# Paths
PROJ_ROOT = Path(__file__).resolve().parents[1]
logger.info(f"PROJ_ROOT path is: {PROJ_ROOT}")

PROJECT_NAME = "{{ cookiecutter.repo_name }}"

# Raw (cached) data is shared across projects and lives outside the repo, following the
# quant convention: ~/Documents/Outliers/data/<research-project>
# (the root can be moved with the OUTLIERS_DATA_DIR environment variable).
RAW_DATA_DIR = DATA_CACHE_DIR / PROJECT_NAME

# Intermediate and processed data stay inside the repo (git-ignored).
DATA_DIR = PROJ_ROOT / "data"
INTERMEDIATE_DATA_DIR = DATA_DIR / "intermediate"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

MODELS_DIR = PROJ_ROOT / "models"

REPORTS_DIR = PROJ_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

# If tqdm is installed, configure loguru with tqdm.write
# https://github.com/Delgan/loguru/issues/135
try:
    from tqdm import tqdm

    logger.remove(0)
    logger.add(lambda msg: tqdm.write(msg, end=""), colorize=True)
except ModuleNotFoundError:
    pass
