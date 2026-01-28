from setuptools import setup, find_packages

setup(
    name="my-python-project",
    version="0.1.0",
    description="A Python project with standard structure",
    author="Your Name",
    author_email="your.email@example.com",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.8",
    install_requires=[],
)
