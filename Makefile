.PHONY: test clean

## Generate a project from the template and check it renders cleanly
test:
	uvx --python 3.11 --with cookiecutter --with pytest pytest -v tests

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache
