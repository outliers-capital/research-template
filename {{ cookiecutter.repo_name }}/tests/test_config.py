from {{ cookiecutter.module_name }} import config


def test_raw_data_is_project_scoped_and_outside_repo():
    assert config.RAW_DATA_DIR.name == config.PROJECT_NAME
    assert config.PROJ_ROOT not in config.RAW_DATA_DIR.parents


def test_intermediate_and_processed_stay_in_repo():
    assert config.INTERMEDIATE_DATA_DIR.parent == config.DATA_DIR
    assert config.PROCESSED_DATA_DIR.parent == config.DATA_DIR
    assert config.PROJ_ROOT in config.DATA_DIR.parents


def test_experiment_outputs_are_outside_repo():
    assert config.PROJ_ROOT not in config.EXPERIMENT_OUTPUTS_DIR.parents
    assert config.EXPERIMENTS_DIR.parent == config.PROJ_ROOT
