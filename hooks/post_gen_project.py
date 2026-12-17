from pathlib import Path

# An embedded project uses the .env of its strategy repo.
if "{{ cookiecutter.placement }}" == "embedded":
    Path(".env").unlink()
