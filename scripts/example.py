"""Example pipeline script — run with: make script SCRIPT=example"""

from app.utils.logging import setup_logging
from app.services.data_pipeline import run_pipeline

setup_logging()
run_pipeline(n_rows=500)
