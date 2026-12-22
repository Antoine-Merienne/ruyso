"""
Everything about the build is in pyproject.toml, except this: the user
booklet (``Documentation/``) is copied into the package as
``ruyso_app/docs``, where the Help panel reads it (``ui/help_panel.py``).
It lives outside ``src`` so that GitHub shows it as the project's
documentation.
"""

import shutil
from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py


class BuildPyWithDocs(build_py):
    def run(self) -> None:
        super().run()
        shutil.copytree(
            "Documentation",
            Path(self.build_lib) / "ruyso_app" / "docs",
            ignore=shutil.ignore_patterns("*.py", "*.toml", "__pycache__"),
            dirs_exist_ok=True,
        )


setup(cmdclass={"build_py": BuildPyWithDocs})
