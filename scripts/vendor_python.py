#!/usr/bin/env python3
"""
Vendor Python dependencies — download wheels for offline installation.
More reliable than pip download for cross-platform compatibility.
"""
import subprocess
import sys
from pathlib import Path

VENDOR_DIR = Path(__file__).parent.parent / "vendor" / "python"
VENDOR_DIR.mkdir(parents=True, exist_ok=True)

# Core requirements (from requirements.txt)
CORE_REQUIREMENTS = [
    "fastapi==0.109.0",
    "uvicorn==0.27.0",
    "sqlalchemy==2.0.25",
    "pydantic==1.10.13",
    "python-multipart==0.0.6",
    "jinja2==3.1.3",
    # Auth (Phase 0)
    "fastapi-users==12.0.0",
    "python-jose[cryptography]==3.3.0",
    "passlib[bcrypt]==1.7.4",
    "email-validator==2.1.0",
    # Async PG (Phase 0)
    "asyncpg==0.29.0",
    # Email (Phase 1)
    "httpx==0.27.0",  # for Resend API
    # Background tasks (Phase 4)
    "apscheduler==3.10.4",
    # R2/S3 (Phase 4)
    "boto3==1.34.0",
]

# Dev requirements
DEV_REQUIREMENTS = [
    "pytest==8.0.0",
    "pytest-asyncio==0.23.0",
    "pytest-cov==4.1.0",
    "httpx==0.27.0",
    "black==24.0.0",
    "ruff==0.2.0",
    "mypy==1.8.0",
]

def download_wheels(requirements: list[str], label: str):
    print(f"📦 Downloading {label} packages...")
    for req in requirements:
        try:
            subprocess.run([
                sys.executable, "-m", "pip", "download",
                req,
                "--dest", str(VENDOR_DIR),
                "--only-binary", ":all:",
                "--platform", "manylinux2014_x86_64",
                "--platform", "linux_x86_64",
                "--python-version", "311",
                "--implementation", "cp",
                "--abi", "cp311",
            ], check=True, capture_output=True)
            print(f"   ✅ {req}")
        except subprocess.CalledProcessError as e:
            # Try without platform constraints (source fallback)
            try:
                subprocess.run([
                    sys.executable, "-m", "pip", "download",
                    req,
                    "--dest", str(VENDOR_DIR),
                ], check=True, capture_output=True)
                print(f"   ✅ {req} (source)")
            except subprocess.CalledProcessError:
                print(f"   ⚠️  {req} — failed (will need internet at install time)")

if __name__ == "__main__":
    print("🐍 Vendoring Python dependencies...")
    download_wheels(CORE_REQUIREMENTS, "core")
    download_wheels(DEV_REQUIREMENTS, "dev")
    print(f"\n✅ All wheels saved to {VENDOR_DIR}")
    print(f"   Total files: {len(list(VENDOR_DIR.glob('*.whl')))} wheels")