import os, shutil
from setuptools import setup
from setuptools.command.build_py import build_py

HERE = os.path.dirname(os.path.abspath(__file__))


class BuildPy(build_py):
    def run(self):
        super().run()
        if not self.dry_run:
            os.makedirs(self.build_lib, exist_ok=True)
            shutil.copy(os.path.join(HERE, "plugin", "server", "tree_watch.html"), self.build_lib)


setup(cmdclass={"build_py": BuildPy})
