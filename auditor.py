import logging
import json
from datetime import datetime, timezone

class Auditor:
    def __init__(self):
        self.events = []
        self.logger = logging.getLogger("agent_harness")

    def log_event(self, request_id, agent_id, tenant_id, tool_id, reason, result, status, invoked, duration_ms):
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "request_id": request_id,
            "agent_id": agent_id,
            "tenant_id": tenant_id,
            "tool_id": tool_id,
            "reason": reason,
            "result": result,
            "status": status,
            "invoked": invoked,
            "duration_ms": duration_ms
        }
        self.events.append(event)
        self.logger.info(json.dumps(event))

        return event

    def get_events(self):
        return self.events