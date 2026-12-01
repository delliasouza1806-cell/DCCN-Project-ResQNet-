"""ResQNet Live Control Centre — application configuration."""

from __future__ import annotations

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Global application settings loaded from environment / .env."""

    # Packet Tracer connection
    PT_HOST: str = "127.0.0.1"
    PT_PORT: int = 39000

    # File paths
    PKT_FILE_PATH: str = (
        "/home/chirag/Desktop/GEC/DCCN/Project/DCCN-Project-ResQNet-/pkt/resqnet_v6.pkt"
    )
    BACKUP_DIR: str = (
        "/home/chirag/Desktop/GEC/DCCN/Project/DCCN-Project-ResQNet-"
        "/resqnet-live-control/data/backups"
    )
    LOG_DIR: str = (
        "/home/chirag/Desktop/GEC/DCCN/Project/DCCN-Project-ResQNet-"
        "/resqnet-live-control/data/logs"
    )
    EVIDENCE_DIR: str = (
        "/home/chirag/Desktop/GEC/DCCN/Project/DCCN-Project-ResQNet-"
        "/resqnet-live-control/data/evidence"
    )
    EXPERIMENT_DIR: str = (
        "/home/chirag/Desktop/GEC/DCCN/Project/DCCN-Project-ResQNet-"
        "/resqnet-live-control/data/experiments"
    )

    # Runtime mode
    OFFLINE_MODE: bool = True

    # App server
    APP_HOST: str = "127.0.0.1"
    APP_PORT: int = 8642

    model_config = {"env_prefix": "RESQNET_", "env_file": ".env", "extra": "ignore"}


settings = Settings()
