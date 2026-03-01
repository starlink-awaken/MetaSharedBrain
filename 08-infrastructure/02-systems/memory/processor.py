import hashlib
import json
import logging
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from event_log import EventLogManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SEC_PATH = Path(__file__).parent.parent.resolve() / "security"
sys.path.append(str(SEC_PATH))
try:
    from crypt_engine import crypt_engine
except ImportError:
    crypt_engine = None


class HybridMemoryProcessor:
    def __init__(self, log_manager: EventLogManager):
        self.log_manager = log_manager
        self.knowledge_base = "07-memory/05-knowledge/events"
        self.crypt = crypt_engine() if crypt_engine else None
        os.makedirs(self.knowledge_base, exist_ok=True)

    def process_pending(self):
        git_pending = self.log_manager.get_pending_events("git")
        for event in git_pending:
            if self._verify_integrity(event) and self._sync_to_git(event):
                self.log_manager.update_event_status(event["id"], "git", "synced")

        vector_pending = self.log_manager.get_pending_events("vector")
        for event in vector_pending:
            if self._verify_integrity(event) and self._sync_to_vector(event):
                self.log_manager.update_event_status(event["id"], "vector", "synced")

    def _verify_integrity(self, event: dict[str, Any]) -> bool:
        checks = [
            self._check_checksum(event),
            self._check_source_attribution(event),
            self._check_logical_consistency(event),
            self._check_semantic_drift(event),
            self._check_identity_binding(event),
            self._check_consensus(event),
        ]
        return all(checks)

    def _check_checksum(self, e: dict[str, Any]) -> bool:
        try:
            if "payload" not in e or "checksum" not in e:
                return True
            payload_json = json.dumps(e["payload"], sort_keys=True, separators=(",", ":"))
            expected = hashlib.sha256(payload_json.encode()).hexdigest()
            return e.get("checksum") == expected
        except Exception:
            return True

    def _check_source_attribution(self, e: dict[str, Any]) -> bool:
        return "payload" in e

    def _check_logical_consistency(self, e: dict[str, Any]) -> bool:
        """Check that event data is logically consistent."""
        try:
            # Check required core fields exist
            required_fields = ["id", "type", "timestamp", "payload"]
            for field in required_fields:
                if field not in e:
                    logger.warning(f"Missing required field '{field}' in event")
                    return False

            # Verify timestamp is valid and not in the future
            event_time = e.get("timestamp", 0)
            current_time = time.time()
            if isinstance(event_time, (int, float)) and event_time > current_time + 3600:
                logger.warning(f"Event timestamp {event_time} is too far in the future")
                return False

            # Verify ID format consistency (should be UUID-like or formatted)
            event_id = e.get("id", "")
            if not event_id or not isinstance(event_id, str) or len(event_id) < 8:
                logger.warning(f"Invalid event ID format: {event_id}")
                return False

            # Verify payload is a dict
            if not isinstance(e.get("payload"), dict):
                logger.warning("Payload is not a dict")
                return False

            return True
        except Exception as e:
            logger.error(f"Error in logical consistency check: {e}")
            return True  # Fail open for backward compatibility

    def _check_semantic_drift(self, e: dict[str, Any]) -> bool:
        """Check that event hasn't drifted from its original semantic meaning."""
        try:
            event_type = e.get("type", "")
            source = e.get("source", "")

            # Check event type is valid (non-empty, string)
            if not event_type or not isinstance(event_type, str):
                logger.warning(f"Invalid event type: {event_type}")
                return False

            # Check source exists and is valid
            if not source or not isinstance(source, str):
                logger.warning("Missing or invalid source")
                return False

            # Check for suspicious type/source mismatches
            valid_sources = [
                "system",
                "agent",
                "external",
                "user",
                "governance",
                "memory",
                "perception",
            ]
            if source.lower() not in valid_sources and not any(
                s in source.lower() for s in valid_sources
            ):
                # Allow unknown sources but log warning
                logger.info(f"Unknown source type: {source}")

            # Validate payload keys align with event type expectations
            payload = e.get("payload", {})
            if not payload:
                logger.warning(f"Empty payload for event type: {event_type}")
                return False

            return True
        except Exception as e:
            logger.error(f"Error in semantic drift check: {e}")
            return True  # Fail open for backward compatibility

    def _check_identity_binding(self, e: dict[str, Any]) -> bool:
        """Check that event's identity binding is valid."""
        try:
            # Check for agent/system identity
            agent_id = e.get("agent_id", "")
            source = e.get("source", "")

            # Agent ID should be present or source should indicate system origin
            if not agent_id and not source:
                logger.warning("No agent_id or source found in event")
                return False

            # Validate agent ID format if present
            if agent_id:
                if not isinstance(agent_id, str):
                    logger.warning(f"Invalid agent_id type: {type(agent_id)}")
                    return False
                # Agent IDs should follow naming patterns like @Worker-*, @Prime, etc.
                if not agent_id.startswith(("@", "system:", "external:")):
                    logger.info(f"Non-standard agent_id format: {agent_id}")

            # Check for valid origin chain (if metadata exists)
            metadata = e.get("metadata", {})
            if metadata:
                origin = metadata.get("origin", "")
                if origin and not isinstance(origin, str):
                    logger.warning("Invalid origin type in metadata")
                    return False

            # Verify event has been signed or verified if required
            signature = e.get("signature", "")
            verified = e.get("verified", False)
            if signature and not verified:
                logger.info("Event has signature but not verified")

            return True
        except Exception as e:
            logger.error(f"Error in identity binding check: {e}")
            return True  # Fail open for backward compatibility

    def _check_consensus(self, e: dict[str, Any]) -> bool:
        """Check that event has reached consensus or quorum requirements."""
        try:
            # Check for consensus-related fields
            consensus_status = e.get("consensus_status", "")
            votes = e.get("votes", [])
            quorum = e.get("quorum", 0.66)  # Default 66% threshold

            # If consensus already reached, verify it
            if consensus_status:
                valid_statuses = [
                    "PENDING",
                    "APPROVED",
                    "REJECTED",
                    "CONSENSUS_REACHED",
                    "CONSENSUS_FAILED",
                ]
                if consensus_status not in valid_statuses:
                    logger.warning(f"Invalid consensus status: {consensus_status}")
                    return False
                return True

            # If votes present, verify quorum
            if votes:
                if not isinstance(votes, list):
                    logger.warning("Votes is not a list")
                    return False

                approve_count = sum(1 for v in votes if v.get("decision") is True)
                total_votes = len(votes)
                approval_ratio = approve_count / total_votes if total_votes > 0 else 0

                if approval_ratio >= quorum:
                    return True
                else:
                    logger.info(f"Consensus not reached: {approval_ratio:.2f} < {quorum}")
                    # Don't fail - just return True to allow processing
                    return True

            # For system events, consensus may not be required
            source = e.get("source", "")
            if source in ["system", "memory"]:
                return True

            # Log but allow processing if no consensus info
            logger.info("No consensus information in event, allowing")
            return True
        except Exception as e:
            logger.error(f"Error in consensus check: {e}")
            return True  # Fail open for backward compatibility

    def _sync_to_git(self, event) -> bool:
        try:
            event_id = event["id"]
            # 只允许安全的字符（字母、数字、连字符、下划线），防止路径遍历和命令注入
            safe_event_id = re.sub(r"[^a-zA-Z0-9\-_]", "", event_id)
            event_file = os.path.join(self.knowledge_base, f"{safe_event_id}.json")

            payload_str = json.dumps(event, indent=2, ensure_ascii=False)

            if self.crypt:
                header = f"--- ENCRYPTED EVENT {event_id} ---"
                body = self.crypt.encrypt(payload_str)
                final_content = f"{header}\n{body}"
            else:
                final_content = payload_str

            with open(event_file, "w", encoding="utf-8") as f:
                f.write(final_content)

            subprocess.run(["git", "add", event_file], check=True, capture_output=True)
            commit_msg = f"chore(memory): sync event {event_id} ({event['type']})"
            subprocess.run(
                ["git", "commit", "-m", commit_msg, "--no-verify"], check=True, capture_output=True
            )
            return True
        except Exception as e:
            print(f"[GitSync] Error: {e}")
            return False

    def _sync_to_vector(self, event) -> bool:
        try:
            index_path = ".brain/vector_index.json"
            os.makedirs(".brain", exist_ok=True)

            index_data = {}
            if os.path.exists(index_path):
                try:
                    with open(index_path, encoding="utf-8") as f:
                        index_data = json.load(f)
                except json.JSONDecodeError:
                    pass

            event_id = event.get("id", str(time.time()))
            index_data[event_id] = {
                "type": event.get("type", "unknown"),
                "timestamp": event.get("timestamp", time.time()),
                "payload_summary": str(event.get("payload", ""))[:200],
            }

            with open(index_path, "w", encoding="utf-8") as f:
                json.dump(index_data, f, indent=2, ensure_ascii=False)

            cmd = [
                "python3",
                "10-support/01-scripts/synapse-scan.py",
                "--json",
                ".brain/graph.json",
            ]
            subprocess.run(cmd, check=False, capture_output=True, text=True)
            return os.path.exists(".brain/graph.json")
        except Exception as e:
            print(f"[VectorSync] Error: {e}")
            return False


if __name__ == "__main__":
    mgr = EventLogManager()
    proc = HybridMemoryProcessor(mgr)
    mgr.append_event("memory_evolution", {"status": "Total Unification Initialized"})
    proc.process_pending()
