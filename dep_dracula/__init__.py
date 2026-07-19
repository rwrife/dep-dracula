"""dep-dracula core package."""

from .pyproject_parser import parse_pyproject_file
from .requirements_parser import parse_requirements_file

__all__ = ["parse_requirements_file", "parse_pyproject_file"]
