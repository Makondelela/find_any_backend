#!/usr/bin/env python3
"""
Package FindFast for Manual Elastic Beanstalk Upload
=====================================================
Creates a deployment zip that can be uploaded via EB Console.
"""

import os
import zipfile
from pathlib import Path
import shutil
import tempfile


def create_deployment_package():
    """Create EB deployment package."""
    project_root = Path(__file__).parent
    output_zip = project_root / "findfast-eb-deploy.zip"

    # Clean up old zip
    if output_zip.exists():
        output_zip.unlink()

    # Files/folders to include
    include_patterns = [
        "app.py",
        "Procfile",
        "requirements.txt",
        "runtime.txt",
        "backend/",
        "user_profile/",
        "templates/",
        "static/",
        "combine_jobs.py",
        "trigger_scrape.py",
        ".ebextensions/",
    ]

    # Files/folders to exclude
    exclude_patterns = [
        "__pycache__",
        "*.pyc",
        "*.pyo",
        "*.pyd",
        ".git",
        ".venv",
        "venv",
        "venv-*",
        ".env",
        ".env.*",
        "data/*.json",
        "*.log",
        ".DS_Store",
        "scrapers/",
        "tests/",
        "docs/",
        "pictures/",
        "style/",
        "*.md",
        "*.bat",
        "*.ps1",
        "*.sh",
        "*.crx",
        "*.pem",
        "monitor_scraper.sh",
        "run_full_pipeline.*",
        "generate_env.py",
        "test_*.py",
        "scrape.code-workspace",
        "package_for_eb.py",
    ]

    print(f"Creating deployment package: {output_zip}")

    with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zf:
        for pattern in include_patterns:
            src = project_root / pattern
            if not src.exists():
                print(f"  WARNING: {pattern} not found, skipping")
                continue

            if src.is_file():
                # Single file
                arcname = pattern
                if not should_exclude(arcname, exclude_patterns):
                    zf.write(src, arcname)
                    print(f"  Added: {arcname}")
            else:
                # Directory - walk all files
                for file_path in src.rglob("*"):
                    if file_path.is_file():
                        arcname = file_path.relative_to(project_root).as_posix()
                        if not should_exclude(arcname, exclude_patterns):
                            zf.write(file_path, arcname)
                            print(f"  Added: {arcname}")

    size_mb = output_zip.stat().st_size / (1024 * 1024)
    print(f"\n✓ Package created: {output_zip} ({size_mb:.1f} MB)")
    print(f"\nUpload this file via EB Console:")
    print(f"  1. Go to AWS Console → Elastic Beanstalk → findfast-env")
    print(f"  2. Upload and deploy → Choose file → {output_zip.name}")
    print(f"  3. Deploy")


def should_exclude(path: str, exclude_patterns: list) -> bool:
    """Check if path matches any exclude pattern."""
    import fnmatch
    for pattern in exclude_patterns:
        if fnmatch.fnmatch(path, pattern):
            return True
        # Also check parent directories
        for part in Path(path).parents:
            if fnmatch.fnmatch(part.name, pattern):
                return True
    return False


if __name__ == "__main__":
    create_deployment_package()