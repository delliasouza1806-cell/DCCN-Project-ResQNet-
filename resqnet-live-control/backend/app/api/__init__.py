"""Export all FastAPI routers."""

from .cli import router as cli_router
from .connection import router as connection_router
from .diagnostics import router as diagnostics_router
from .events import router as events_router
from .experiments import router as experiments_router
from .health import router as health_router
from .reports import router as reports_router
from .topology import router as topology_router

__all__ = [
    "cli_router",
    "connection_router",
    "diagnostics_router",
    "events_router",
    "experiments_router",
    "health_router",
    "reports_router",
    "topology_router",
]

