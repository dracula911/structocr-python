from setuptools import setup, find_packages
from pathlib import Path


ROOT = Path(__file__).parent
VERSION = {}
exec((ROOT / "structocr" / "version.py").read_text(encoding="utf-8"), VERSION)

setup(
    name="structocr",
    version=VERSION["__version__"],
    description="Structured OCR & ID Verification API SDK for Python: driver license front+back PDF417 verification, PDF table extraction, image-to-excel, passports, visas, proof of address, health cards, vehicle registrations, invoices, and bills of lading.",
    keywords=[
        "ocr",
        "driver license verification",
        "pdf417",
        "aamva",
        "pdf table extraction",
        "pdf to json",
        "image to excel",
        "passport ocr",
        "mrz",
        "id card ocr",
        "driver license ocr",
        "heic ocr",
        "health card ocr",
        "proof of address ocr",
        "visa ocr",
        "vin ocr",
        "vin pro ocr",
        "vehicle registration ocr",
        "auto insurance ocr",
        "invoice ocr",
        "receipt ocr",
        "bill of lading ocr",
        "freight ocr",
        "kyc",
        "zero data retention",
        "document ai",
        "structocr",
    ],
    long_description=(ROOT / "README.md").read_text(encoding="utf-8"),
    long_description_content_type="text/markdown",
    license="MIT",
    license_files=("LICENSE",),

    author="StructOCR Team",
    author_email="support@structocr.com",

    url="https://structocr.com",

    project_urls={
        "Homepage": "https://structocr.com",
        "Documentation": "https://structocr.com/developers",
        "OpenAPI Spec": "https://structocr.com/openapi.json",
        "LLMs.txt": "https://structocr.com/llms.txt",
        "Get a free API key": "https://structocr.com/register?utm_source=pypi&utm_medium=project_urls&utm_campaign=sdk",
        "Source": "https://github.com/dracula911/structocr-python",
        "Tracker": "https://github.com/dracula911/structocr-python/issues",
    },

    packages=find_packages(),
    install_requires=[
        "requests>=2.25.0",
    ],
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Scientific/Engineering :: Image Recognition",
    ],
    python_requires='>=3.7',
)
