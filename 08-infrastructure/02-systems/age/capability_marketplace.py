"""
AGE Capability Marketplace
Plugin discovery and management system for AGE capabilities.
Finds and loads capabilities from both the built-in capabilities/ directory
and user-supplied external plugin directories.
"""

from __future__ import annotations

import importlib
import importlib.util
import inspect
import logging
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .capability import Capability

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------


@dataclass
class CapabilityPlugin:
    """Metadata descriptor for a discovered capability plugin."""

    name: str
    version: str
    description: str
    author: str
    tags: list[str] = field(default_factory=list)
    module_path: str = ""          # dotted module path or absolute file path
    class_name: str = ""           # Python class name inside the module
    installed: bool = False
    health_status: str = "unknown"
    # Runtime reference – populated after installation
    _instance: Capability | None = field(default=None, repr=False, compare=False)


# ---------------------------------------------------------------------------
# CapabilityMarketplace
# ---------------------------------------------------------------------------


class CapabilityMarketplace:
    """Discover, register, and manage AGE capabilities as plugins.

    Parameters
    ----------
    engine:
        Optional AGEEngine reference.  When provided, ``install()`` and
        ``uninstall()`` delegate to the engine's ``capability_manager``.
        When ``None`` the marketplace operates in stand-alone mode and
        maintains its own internal registry.
    builtin_dir:
        Path to the built-in capabilities directory.  Defaults to the
        ``capabilities/`` sub-package next to this file.
    """

    def __init__(
        self,
        engine: Any | None = None,
        builtin_dir: Path | None = None,
    ) -> None:
        self._engine = engine
        self._builtin_dir: Path = (
            builtin_dir
            if builtin_dir is not None
            else Path(__file__).parent / "capabilities"
        )
        # catalog: name → CapabilityPlugin
        self._catalog: dict[str, CapabilityPlugin] = {}
        # installed registry: name → Capability instance
        self._registry: dict[str, Capability] = {}

    # ------------------------------------------------------------------
    # Discovery
    # ------------------------------------------------------------------

    def discover_builtin(self) -> list[CapabilityPlugin]:
        """Scan the built-in ``capabilities/`` directory for Capability subclasses.

        Returns
        -------
        list[CapabilityPlugin]
            One entry per discovered class.  Plugins are also registered in
            the internal catalog but *not* auto-installed.
        """
        return self._discover_directory(
            self._builtin_dir,
            package_prefix="age.capabilities",
        )

    def discover_external(self, plugin_dir: Path) -> list[CapabilityPlugin]:
        """Scan *plugin_dir* for capability plugins.

        The directory is added to ``sys.path`` if not already present so
        that modules can be imported without a package prefix.

        Parameters
        ----------
        plugin_dir:
            Filesystem path to a directory containing ``*.py`` files that
            define :class:`~age.capability.Capability` subclasses.

        Returns
        -------
        list[CapabilityPlugin]
            Discovered plugins (also added to catalog, not auto-installed).
        """
        plugin_dir = Path(plugin_dir)
        if not plugin_dir.exists():
            logger.warning("External plugin directory does not exist: %s", plugin_dir)
            return []

        dir_str = str(plugin_dir)
        if dir_str not in sys.path:
            sys.path.insert(0, dir_str)

        return self._discover_directory(plugin_dir, package_prefix=None)

    # ------------------------------------------------------------------
    # Registry management
    # ------------------------------------------------------------------

    def install(self, plugin: CapabilityPlugin) -> bool:
        """Instantiate *plugin* and register it.

        When an ``AGEEngine`` was provided at construction the capability is
        registered with the engine's ``capability_manager`` as well.

        Parameters
        ----------
        plugin:
            A :class:`CapabilityPlugin` previously returned by a ``discover_*``
            call.  The ``class_name`` and ``module_path`` fields must be set.

        Returns
        -------
        bool
            ``True`` on success, ``False`` if instantiation failed.
        """
        try:
            instance = self._load_instance(plugin)
            plugin._instance = instance
            plugin.installed = True

            # Keep catalog up-to-date
            self._catalog[plugin.name] = plugin
            # Local registry
            self._registry[plugin.name] = instance

            # Engine integration
            if self._engine is not None:
                cap_mgr = getattr(self._engine, "capability_manager", None)
                if cap_mgr and hasattr(cap_mgr, "capabilities"):
                    cap_mgr.capabilities[plugin.name] = instance

            # Call on_load lifecycle hook
            instance.on_load()
            plugin.health_status = "healthy" if instance.health_check() else "degraded"

            logger.info("Installed capability plugin: %s v%s", plugin.name, plugin.version)
            return True

        except Exception as exc:  # noqa: BLE001
            logger.error("Failed to install plugin %r: %s", plugin.name, exc)
            plugin.health_status = "error"
            return False

    def uninstall(self, capability_name: str) -> bool:
        """Gracefully unload and remove *capability_name* from the registry.

        Parameters
        ----------
        capability_name:
            The ``name`` attribute of the plugin to remove.

        Returns
        -------
        bool
            ``True`` if the capability was found and removed, ``False`` if it
            was not registered.
        """
        instance = self._registry.pop(capability_name, None)
        if instance is None:
            logger.warning("Cannot uninstall %r: not installed.", capability_name)
            return False

        # Lifecycle hook
        try:
            instance.on_unload()
        except Exception as exc:  # noqa: BLE001
            logger.warning("on_unload raised for %r: %s", capability_name, exc)

        # Update catalog entry
        if capability_name in self._catalog:
            self._catalog[capability_name].installed = False
            self._catalog[capability_name]._instance = None
            self._catalog[capability_name].health_status = "unloaded"

        # Engine integration
        if self._engine is not None:
            cap_mgr = getattr(self._engine, "capability_manager", None)
            if cap_mgr and hasattr(cap_mgr, "capabilities"):
                cap_mgr.capabilities.pop(capability_name, None)

        logger.info("Uninstalled capability plugin: %s", capability_name)
        return True

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def list_available(self) -> list[dict[str, Any]]:
        """Return the catalog of all *known* capabilities (installed or not)."""
        return [self._plugin_to_dict(p) for p in self._catalog.values()]

    def list_installed(self) -> list[dict[str, Any]]:
        """Return only the currently *installed* capabilities."""
        return [
            self._plugin_to_dict(p)
            for p in self._catalog.values()
            if p.installed
        ]

    def get_capability_info(self, name: str) -> dict[str, Any] | None:
        """Get detailed info for the capability identified by *name*.

        Returns
        -------
        dict | None
            Metadata dict, or ``None`` if the capability is not in the catalog.
        """
        plugin = self._catalog.get(name)
        if plugin is None:
            return None
        info = self._plugin_to_dict(plugin)
        # Augment with live health check if installed
        if plugin._instance is not None:
            try:
                healthy = plugin._instance.health_check()
                info["health_status"] = "healthy" if healthy else "degraded"
            except Exception:  # noqa: BLE001
                info["health_status"] = "error"
        return info

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _discover_directory(
        self,
        directory: Path,
        package_prefix: str | None,
    ) -> list[CapabilityPlugin]:
        """Scan *directory* for Python modules containing Capability subclasses."""
        plugins: list[CapabilityPlugin] = []

        for py_file in sorted(directory.glob("*.py")):
            if py_file.name.startswith("_"):
                continue
            try:
                module = self._import_module(py_file, package_prefix)
                if module is None:
                    continue
                for _name, obj in inspect.getmembers(module, inspect.isclass):
                    if (
                        obj is not Capability
                        and issubclass(obj, Capability)
                        and obj.__module__ == module.__name__
                    ):
                        plugin = self._class_to_plugin(obj, py_file, package_prefix)
                        if plugin is not None:
                            self._catalog[plugin.name] = plugin
                            plugins.append(plugin)
            except Exception as exc:  # noqa: BLE001
                logger.warning("Error scanning %s: %s", py_file, exc)

        return plugins

    def _import_module(
        self,
        py_file: Path,
        package_prefix: str | None,
    ) -> Any | None:
        """Import a Python file as a module."""
        stem = py_file.stem

        if package_prefix:
            module_name = f"{package_prefix}.{stem}"
            try:
                return importlib.import_module(module_name)
            except ImportError:
                pass

        # Fall back to spec-based loading
        spec = importlib.util.spec_from_file_location(stem, py_file)
        if spec is None or spec.loader is None:
            return None
        module = importlib.util.module_from_spec(spec)
        sys.modules[stem] = module
        spec.loader.exec_module(module)  # type: ignore[union-attr]
        return module

    def _class_to_plugin(
        self,
        cls: type,
        py_file: Path,
        package_prefix: str | None,
    ) -> CapabilityPlugin | None:
        """Build a CapabilityPlugin descriptor from a Capability subclass."""
        try:
            # Instantiate temporarily to read metadata; provide a dummy Path
            # for capabilities that require root_dir.
            try:
                instance = cls(Path("."))
            except TypeError:
                instance = cls()  # type: ignore[call-arg]

            meta = instance.get_metadata()
            module_path = (
                f"{package_prefix}.{py_file.stem}"
                if package_prefix
                else str(py_file)
            )
            return CapabilityPlugin(
                name=meta.name,
                version=meta.version,
                description=meta.description,
                author=meta.author,
                tags=[],
                module_path=module_path,
                class_name=cls.__name__,
                installed=False,
                health_status="unknown",
            )
        except Exception as exc:  # noqa: BLE001
            logger.debug("Could not build plugin from %s: %s", cls.__name__, exc)
            return None

    def _load_instance(self, plugin: CapabilityPlugin) -> Capability:
        """Load the Capability class and return a fresh instance."""
        # Try dotted module path first
        if plugin.module_path and not plugin.module_path.endswith(".py"):
            try:
                module = importlib.import_module(plugin.module_path)
                cls = getattr(module, plugin.class_name)
                try:
                    return cls(Path("."))
                except TypeError:
                    return cls()  # type: ignore[call-arg]
            except (ImportError, AttributeError):
                pass

        # Fall back to file path
        file_path = Path(plugin.module_path)
        spec = importlib.util.spec_from_file_location(
            plugin.class_name, file_path
        )
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot load module from {plugin.module_path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)  # type: ignore[union-attr]
        cls = getattr(module, plugin.class_name)
        try:
            return cls(Path("."))
        except TypeError:
            return cls()  # type: ignore[call-arg]

    @staticmethod
    def _plugin_to_dict(plugin: CapabilityPlugin) -> dict[str, Any]:
        """Convert a CapabilityPlugin to a plain dict (JSON-serialisable)."""
        return {
            "name": plugin.name,
            "version": plugin.version,
            "description": plugin.description,
            "author": plugin.author,
            "tags": plugin.tags,
            "module_path": plugin.module_path,
            "class_name": plugin.class_name,
            "installed": plugin.installed,
            "health_status": plugin.health_status,
        }
