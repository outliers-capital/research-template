import tomllib

from {{ cookiecutter.module_name }} import config


def test_quant_root_is_where_pyproject_points():
    pyproject = tomllib.loads((config.PROJ_ROOT / "pyproject.toml").read_text())
    path = pyproject["tool"]["uv"]["sources"]["quant"]["path"]
    assert config.QUANT_ROOT == (config.PROJ_ROOT / path).resolve()


def test_raw_data_is_project_scoped_and_outside_repo():
    assert config.RAW_DATA_DIR.name == config.PROJECT_NAME
    assert config.PROJ_ROOT not in config.RAW_DATA_DIR.parents


def test_intermediate_and_processed_stay_in_repo():
    assert config.INTERMEDIATE_DATA_DIR.parent == config.DATA_DIR
    assert config.PROCESSED_DATA_DIR.parent == config.DATA_DIR
    assert config.PROJ_ROOT in config.DATA_DIR.parents


def test_studies_are_in_repo():
    assert config.STUDIES_DIR.parent == config.PROJ_ROOT
