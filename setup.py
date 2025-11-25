import os
from setuptools import setup, find_packages

setup(
    name="google-ads-audit",
    version="0.1.0",
    author="Marketing Scientist",
    description="A CLI tool to audit Google Ads accounts for tracking and health issues.",
    long_description=open("README.md").read() if os.path.exists("README.md") else "",
    long_description_content_type="text/markdown",
    url="https://github.com/forestSKYwind/google-ads-audit-cli",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "google-ads>=23.0.0",
        "pandas>=2.0.0",
        "jinja2>=3.1.0",
    ],
    entry_points={
        "console_scripts": [
            "ga-audit=ga_audit.cli:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
)

