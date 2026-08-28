"""FastAPI application entry point for DeployFlow."""

import os

from fastapi import FastAPI

APP_VERSION = os.getenv("DEPLOYFLOW_VERSION", "0.1.0")

app = FastAPI(title="DeployFlow", version=APP_VERSION)


@app.get("/")
def root() -> dict[str, str]:
    """Identify the application."""
    return {"name": "DeployFlow"}


@app.get("/health")
def health() -> dict[str, str]:
    """Report application health."""
    return {"status": "healthy"}


@app.get("/version")
def version() -> dict[str, str]:
    """Return the configured application version."""
    return {"version": APP_VERSION}
