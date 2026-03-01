import builtins
import os
import shutil
import sys
from collections.abc import Callable
from functools import wraps


class SecurityViolationError(PermissionError):
    """Raised when an Agent attempts to bypass the In-situ Governor or Layer Isolation."""

    pass


class ProxyTrap:
    """
    RFC-005 Implementation: Kernel-like Trap Controller.
    Intercepts physical IO calls to enforce L0 Constitution and Layer Isolation.
    Extends interception to destructive OS operations (remove, rename, etc.).
    """

    def __init__(self, governor=None):
        self.governor = governor
        self._original_open = builtins.open
        self._originals: dict[str, Callable] = {}
        self._in_trap = False  # Recursion Guard
        self._active = False

    def _get_caller_identity(self) -> str:
        """Dynamically extracts the worker_id from environment or call stack."""
        # 1. Check environment (Standard Phase 3 mechanism)
        env_role = os.environ.get("SHAREDBRAIN_USER_ROLE")
        if env_role:
            return env_role

        try:
            import traceback
            stack = traceback.extract_stack()
            # Walk up the stack to find the first module outside of governance/operators
            for frame in reversed(stack):
                filename = frame.filename
                if "proxy_trap.py" in filename or "ils_core.py" in filename:
                    continue
                # If we find a worker script, return its name
                if "05-actors/03-workers" in filename:
                    return f"@Worker-{os.path.basename(filename).replace('.py', '')}"

            # Fallback to CURRENT_SESSION.md if stack trace is ambiguous
            session_path = "/Volumes/Model/Workspace/SharedBrain/00-origin/05-identity/CURRENT_SESSION.md"
            if os.path.exists(session_path):
                with self._original_open(session_path, "r") as f:
                    content = f.read()
                    import re
                    match = re.search(r"Current Possession\*\*: `(.*?)`", content)
                    if match:
                        return match.group(1)
        except Exception:
            pass

        return "@Unknown-Carrier"

    def _get_actor_level(self, caller: str) -> int:
        """Resolves the numeric level of the actor (Circle)."""
        if self.governor and hasattr(self.governor, "get_actor_level"):
            return self.governor.get_actor_level(caller)

        if caller in ["@Prime", "@System-S3", "@ILS-Core"]:
            return -2


        # Priority to environment variable
        env_circle = os.environ.get("SHAREDBRAIN_USER_CIRCLE")
        if env_circle is not None:
            try:
                return int(env_circle)
            except ValueError:
                pass

        return 4 # Default to lowest privilege

    def _check_access(self, target_path: str, operation: str, mode: str = "w") -> bool:
        """
        Generic access check for any IO operation.
        Returns True if permitted, raises SecurityViolationError if blocked.
        """
        if self._in_trap or not self.governor:
            return True

        self._in_trap = True
        try:
            caller = self._get_caller_identity()
            actor_level = self._get_actor_level(caller)
            is_write = operation in ["write", "delete", "rename", "mkdir"] or any(m in mode for m in "wax+")

            # Skip read-only checks for governance files to avoid infinite loops
            if "governance" in str(target_path) and not is_write:
                return True

            # Detect target layer level
            if hasattr(self.governor, "get_layer_numeric"):
                target_level = self.governor.get_layer_numeric(str(target_path))
            else:
                target_level = self._detect_layer_heuristic(str(target_path))

            # HARD INTERCEPTION: Block lower layers writing to higher layers
            permitted = True
            reason = "Authorized"
            revert_info = None

            if is_write and actor_level > target_level:
                permitted = False
                reason = f"Hard Layer Violation: Actor Level {actor_level} cannot write to Target Level {target_level}"

            # S3: Capture Ghost Snapshot for high-value targets (L <= 2) before modification
            if permitted and is_write and target_level <= 2:
                try:
                    if hasattr(self.governor, "capture_snapshot"):
                        revert_info = self.governor.capture_snapshot(str(target_path))
                except Exception as e:
                    print(f"[S3_WARNING] Snapshot failed: {e}", file=sys.stderr)

            # Formal governance logic check
            if permitted:

                from unified_models import ActionIntent
                intent = ActionIntent(
                    actor=caller,
                    operation=operation,
                    target_path=str(target_path),
                    target_layer=target_level,
                    actor_layer=actor_level,
                )

                if hasattr(self.governor, "pre_action_intercept"):
                    permitted = self.governor.pre_action_intercept(intent, actor_layer=actor_level)
                    if not permitted:
                        reason = "Governance Policy Block"
                elif hasattr(self.governor, "validate"):
                    res = self.governor.validate(intent)
                    permitted = getattr(res, "valid", res is True)
                    if not permitted:
                        reason = "Validation Failed"

            # Audit to Event Log
            event_id = "unknown"
            try:
                from ils_core import EventType
                event_id = self.governor.log_event(
                    event_type=EventType.AUDIT if permitted else EventType.LAYER_VIOLATION,
                    actor=caller,
                    action=f"{operation}({mode})" if mode != "w" else operation,
                    target=str(target_path),
                    result="success" if permitted else "blocked",
                    payload={
                        "reason": reason,
                        "actor_level": actor_level,
                        "target_level": target_level,
                        "revert_info": revert_info
                    }
                )
            except Exception as e:
                print(f"[SECURITY_CRITICAL] Failed to log violation: {e}", file=sys.stderr)

            if not permitted:
                error_msg = (
                    f"\n🛡️  [S4_BLOCK] Constitution Violation: {caller} (L{actor_level}) blocked from {operation} access to {target_path} (L{target_level}).\n"
                    f"   Reason: {reason}\n"
                    f"   Event ID: {event_id}\n"
                    f"   👉 PROACTIVE HEALING: If this was an error, run './brain heal {event_id}'.\n"
                    f"   👉 GOVERNANCE: If this change is intentional, please propose an RFC first."
                )
                raise SecurityViolationError(error_msg)


            return True
        finally:
            self._in_trap = False

    def open_trap(self, file, mode="r", *args, **kwargs):
        """Intercepted builtins.open call."""
        if not self._in_trap:
            self._check_access(str(file), "read" if "r" in mode and "+" not in mode else "write", mode)
        return self._original_open(file, mode, *args, **kwargs)

    def _wrap_destructive(self, func_name: str, op_name: str):
        """Wraps a function from 'os' or 'shutil' with access checks."""
        original = getattr(os if hasattr(os, func_name) else shutil, func_name)

        @wraps(original)
        def trapped_func(path, *args, **kwargs):
            if not self._in_trap:
                self._check_access(str(path), op_name)
            return original(path, *args, **kwargs)

        return trapped_func

    def _wrap_rename(self, func_name: str):
        """Special wrapper for rename operations involving source and target."""
        original = getattr(os, func_name)

        @wraps(original)
        def trapped_rename(src, dst, *args, **kwargs):
            if not self._in_trap:
                self._check_access(str(src), "delete")
                self._check_access(str(dst), "write")
            return original(src, dst, *args, **kwargs)

        return trapped_rename

    def activate(self):
        """Engage the Monkey Patches for all IO vectors."""
        if self._active:
            return

        builtins.open = self.open_trap

        # OS Destructive functions
        for func in ["remove", "unlink", "rmdir", "removedirs"]:
            if hasattr(os, func):
                self._originals[f"os.{func}"] = getattr(os, func)
                setattr(os, func, self._wrap_destructive(func, "delete"))

        for func in ["mkdir", "makedirs"]:
            if hasattr(os, func):
                self._originals[f"os.{func}"] = getattr(os, func)
                setattr(os, func, self._wrap_destructive(func, "mkdir"))

        for func in ["rename", "replace"]:
            if hasattr(os, func):
                self._originals[f"os.{func}"] = getattr(os, func)
                setattr(os, func, self._wrap_rename(func))

        # Shutil high-level destructive
        if hasattr(shutil, "rmtree"):
            self._originals["shutil.rmtree"] = shutil.rmtree
            shutil.rmtree = self._wrap_destructive("rmtree", "delete")

        self._active = True

    def deactivate(self):
        """Restore all original functions."""
        if not self._active:
            return

        builtins.open = self._original_open
        for key, original in self._originals.items():
            parts = key.split(".")
            module_name, func_name = parts[0], parts[1]
            module = os if module_name == "os" else shutil
            setattr(module, func_name, original)
        self._originals.clear()
        self._active = False

    def _detect_layer_heuristic(self, path: str) -> int:
        """Fallback heuristic layer detection."""
        if any(p in str(path) for p in ["00-", "01-", "02-"]):
            return 0
        if any(p in str(path) for p in ["03-", "04-"]):
            return 2
        return 4


# Singleton instance
trap_controller = ProxyTrap()
