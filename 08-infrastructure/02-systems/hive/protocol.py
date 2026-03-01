"""
Hive Protocol Standard
Location: 08-infrastructure/02-systems/hive/protocol.py
Description: Standardizes signals for inter-agent communication.
"""

import json
from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class HiveSignal:
    source: str
    topic: str
    action: str  # "REMEDIATE", "EVOLVE", "AUDIT", "NOTIFY"
    status: str  # "START", "SUCCESS", "FAILURE"
    data: dict[str, Any]

    def to_json(self):
        return json.dumps(asdict(self))

    @classmethod
    def from_bus_record(cls, record: dict[str, Any]):
        p = record['payload']
        return cls(
            source=record['source'],
            topic=record['topic'],
            action=p.get('action', 'NOTIFY'),
            status=p.get('status', 'UNKNOWN'),
            data=p.get('data', {})
        )
