"""PKT file backup / restore service."""

from __future__ import annotations

import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

from app.config import settings


class BackupService:
    """Create, list and restore .pkt backups."""

    def __init__(self, backup_dir: str | None = None) -> None:
        self.backup_dir = Path(backup_dir or settings.BACKUP_DIR)
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    # ── public API ───────────────────────────────────────────────────────

    def create_backup(self, pkt_path: str, reason: str = "manual") -> str:
        """Copy *pkt_path* into the backup directory. Returns the backup path."""
        src = Path(pkt_path)
        if not src.exists():
            raise FileNotFoundError(f"Source file not found: {pkt_path}")

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        safe_reason = reason.replace(" ", "_").replace("/", "_")[:40]
        backup_name = f"resqnet_backup_{timestamp}_{safe_reason}.pkt"
        dest = self.backup_dir / backup_name

        shutil.copy2(str(src), str(dest))
        return str(dest)

    def list_backups(self) -> list[dict[str, str]]:
        """Return metadata for every backup on disk."""
        backups: list[dict[str, str]] = []
        if not self.backup_dir.exists():
            return backups

        for entry in sorted(self.backup_dir.iterdir(), reverse=True):
            if entry.suffix == ".pkt":
                stat = entry.stat()
                backups.append(
                    {
                        "filename": entry.name,
                        "path": str(entry),
                        "size_bytes": str(stat.st_size),
                        "created_at": datetime.utcfromtimestamp(stat.st_ctime).isoformat(),
                    }
                )
        return backups

    def restore_backup(self, backup_path: str, target_path: str) -> bool:
        """Overwrite *target_path* with the specified backup. Returns success."""
        src = Path(backup_path)
        if not src.exists():
            raise FileNotFoundError(f"Backup file not found: {backup_path}")

        dest = Path(target_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(src), str(dest))
        return True
