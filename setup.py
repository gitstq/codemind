#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CodeMind - 智能代码知识图谱可视化工具
"""

from setuptools import setup, find_packages
import os

# 读取 README
long_description = ""
if os.path.exists("README.md"):
    with open("README.md", "r", encoding="utf-8") as fh:
        long_description = fh.read()

# 读取依赖
requirements = []
if os.path.exists("requirements.txt"):
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="codemind",
    version="1.0.0",
    author="gitstq",
    author_email="",
    description="智能代码知识图谱可视化工具 - 将代码库转换为交互式知识图谱",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gitstq/codemind",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "codemind=codemind.cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "codemind": ["templates/*.html"],
    },
)
