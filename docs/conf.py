# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

import sys
import os
from datetime import date
from pathlib import Path
import re

sys.path.insert(0, os.path.abspath('../'))

# Avoid importing package modules (which require runtime deps like discord)
# during docs build: read __version__ from source instead.
def _read_version() -> str:
    init_file = Path(__file__).resolve().parent.parent / "discord_i18n" / "__init__.py"
    text = init_file.read_text(encoding="utf-8")
    m = re.search(r'__version__\s*=\s*"([^"]+)"', text)
    return m.group(1) if m else "0.0.0"

project = 'dpy-i18n'
copyright = f'{date.today().year}, Lukas9627'
author = 'Lukas9627'
release = _read_version()

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.intersphinx",
    "sphinx_copybutton",
    "sphinx_autodoc_typehints",
    "myst_parser",
    "sphinx_design",
]

autodoc_mock_imports = ["discord", "yaml"]

intersphinx_mapping = {
    "py": ("https://docs.python.org/3", None),
}

templates_path = ['_templates']
exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']



# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'furo'
html_static_path = ['_static']
