.PHONY: test clean

## Generate a project from the template and check it renders cleanly
test:
	uvx --with cookiecutter --with pytest pytest -v tests

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache
