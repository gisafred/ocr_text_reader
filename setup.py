from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="text-scanner",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A GUI-based printed text scanner using PyTesseract",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/text-scanner",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "pytesseract==0.3.10",
        "opencv-python==4.9.0.80",
        "Pillow==10.1.0",
        "numpy==1.26.0",
    ],
    entry_points={
        "console_scripts": [
            "text-scanner=main:main",
        ],
    },
)