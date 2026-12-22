"""Simule une panne locale. Aucun envoi réseau."""
import json
import uuid
from datetime import datetime, timezone

def fault(borne):
    return dict(message_id=str(uuid.uuid4()), borne_id=borne,
                event_type="FAULT", status="Hors service",
                timestamp=datetime.now(timezone.utc).isoformat(),
                error_code="SIMULATED_CONNECTOR_ERROR")

if __name__ == "__main__":
    print(json.dumps(fault("B001"), indent=2))
