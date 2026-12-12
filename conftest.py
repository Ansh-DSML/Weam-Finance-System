"""
FILE: conftest.py
DOES: Makes every test hermetic: no developer .env file can change a test result.
HOLDS: Sets WEAM_ENV_FILE to empty before any service settings module is imported.
"""
import os

os.environ.setdefault("WEAM_ENV_FILE", "")
