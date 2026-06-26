import time
from datetime import datetime, timezone
from app.models import AuditLog
import structlog

logger = structlog.get_logger(__name__)

class TelemetryManager:
    """Singleton to track metrics and audit logs."""
    def __init__(self):
        self.start_time = time.time()
        self.requests_count = 0
        self.updates_count = 0
        self.audit_logs = []

    def log_request(self):
        self.requests_count += 1

    def log_update(self):
        self.updates_count += 1

    def get_uptime(self) -> str:
        seconds = int(time.time() - self.start_time)
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours}h {minutes}m"

    def record_audit(self, action: str, endpoint: str, prev_id: str = None, new_id: str = None):
        log = AuditLog(
            timestamp=datetime.now(timezone.utc).isoformat(),
            action=action,
            endpoint=endpoint,
            previous_version_id=prev_id,
            new_version_id=new_id
        )
        self.audit_logs.append(log)
        # Cap audit logs at 1000 to prevent memory leak
        if len(self.audit_logs) > 1000:
            self.audit_logs.pop(0)

telemetry = TelemetryManager()
