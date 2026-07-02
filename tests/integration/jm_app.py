"""Minimal ds-api app slice mounting the job manager (integration test target)."""

from tashtiot_apis_library import general_create_app
from tashtiot_apis_library.job_manager import enable_job_manager

app = general_create_app(enable_probes=True)
enable_job_manager(app, prefix="/api/v1", known_operations={"echo"})
