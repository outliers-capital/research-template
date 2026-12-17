import keyword
import re
import sys

module_name = "{{ cookiecutter.module_name }}"

# Import and package names of the direct dependencies of quant and the template.
DEPENDENCIES = {
    "bson", "cmake", "dotenv", "features", "holidays", "ipython", "ipywidgets", "joblib",
    "loguru", "nanobind", "ninja", "numpy", "openpyxl", "optuna", "orjson", "pandas",
    "pastas", "plotly", "plotly_resampler", "polars", "pymongo", "pytest",
    "python_dotenv", "pyvinecopulib", "quant", "ruff", "scikit_build_core",
    "scikit_learn", "scipy", "sklearn", "sortedcontainers", "tqdm", "umap",
    "umap_learn", "yfinance", "zstandard",
}

if (
    not re.fullmatch(r"[a-z][a-z0-9_]*", module_name)
    or keyword.iskeyword(module_name)
    or module_name in sys.stdlib_module_names
    or module_name in DEPENDENCIES
):
    sys.exit(
        f"'{module_name}' can't be used as a Python package name. Choose a project name that "
        "starts with a letter, has only unaccented letters, digits, spaces, '-' and '_', and is "
        "not a Python keyword, a standard library module, 'quant', 'features' or a dependency of "
        "the project."
    )
