#!/usr/bin/env python3
"""
Setup script for Tortuosity Calculator package.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the contents of README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text()

setup(
    name="tortupath3d",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="TortuPath3D: A professional tool for calculating tortuosity in 3D porous media",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/tortupath3d",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Physics",
        "Topic :: Scientific/Engineering :: Mathematics",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "numpy>=1.21.0",
        "matplotlib>=3.5.0",
        "tqdm>=4.64.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=22.0.0",
            "flake8>=5.0.0",
            "mypy>=0.991",
        ],
        "docs": [
            "sphinx>=5.0.0",
            "sphinx-rtd-theme>=1.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "tortupath3d=tortupath3d.main:main",
        ],
    },
    keywords=[
        "tortuosity",
        "porous media",
        "pathfinding",
        "materials science",
        "fluid dynamics",
        "BFS",
        "3D analysis",
    ],
    project_urls={
        "Bug Reports": "https://github.com/yourusername/tortupath3d/issues",
        "Source": "https://github.com/yourusername/tortupath3d",
        "Documentation": "https://tortupath3d.readthedocs.io/",
    },
)