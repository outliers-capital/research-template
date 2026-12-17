import keyword
import re
import sys

module_name = "{{ cookiecutter.module_name }}"

if (
    not re.fullmatch(r"[a-z][a-z0-9_]*", module_name)
    or keyword.iskeyword(module_name)
    or module_name in sys.stdlib_module_names
    or module_name in ("quant", "features")
):
    sys.exit(
        f"'{module_name}' can't be used as a Python package name. Choose a project name that "
        "starts with a letter, has only unaccented letters, digits, spaces, '-' and '_', and is "
        "not a Python keyword, a standard library module, 'quant' or 'features'."
    )
