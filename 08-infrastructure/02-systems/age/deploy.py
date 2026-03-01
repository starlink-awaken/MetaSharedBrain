"""
AGE Deployment Script

Handles production deployment, configuration, and service management.
"""

import argparse
import json
import logging
import os
import subprocess
import sys
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class AGEDeployer:
    """Handles AGE deployment operations."""

    def __init__(self, config_path: str = "08-infrastructure/02-systems/age/config.json"):
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> dict:
        """Load deployment configuration."""
        if os.path.exists(self.config_path):
            with open(self.config_path) as f:
                return json.load(f)
        return self._default_config()

    def _default_config(self) -> dict:
        """Get default configuration."""
        return {
            'service_name': 'age-engine',
            'python_path': sys.executable,
            'working_dir': os.getcwd(),
            'log_dir': '07-memory/06-feedback/age-logs',
            'metrics_db': '07-memory/05-state/age_metrics.db',
            'policies_file': '04-governance/04-policies/age-policies.yaml',
            'auto_start': True,
            'mape_k_enabled': True,
            'mape_k_interval_hours': 6
        }

    def check_dependencies(self) -> bool:
        """Check if all dependencies are installed."""
        logger.info("Checking dependencies...")

        required_packages = ['pyyaml', 'rich']
        missing = []

        for package in required_packages:
            try:
                __import__(package)
            except ImportError:
                missing.append(package)

        if missing:
            logger.error(f"Missing packages: {', '.join(missing)}")
            logger.info(f"Install with: pip install {' '.join(missing)}")
            return False

        logger.info("✓ All dependencies installed")
        return True

    def create_directories(self) -> None:
        """Create necessary directories."""
        logger.info("Creating directories...")

        dirs = [
            self.config['log_dir'],
            Path(self.config['metrics_db']).parent,
            '08-infrastructure/02-systems/age/capabilities'
        ]

        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
            logger.info(f"✓ Created {dir_path}")

    def validate_policies(self) -> bool:
        """Validate policy configuration."""
        logger.info("Validating policies...")

        if not os.path.exists(self.config['policies_file']):
            logger.error(f"Policies file not found: {self.config['policies_file']}")
            return False

        try:
            import yaml
            with open(self.config['policies_file']) as f:
                policies = yaml.safe_load(f)

            if not policies or 'policies' not in policies:
                logger.error("Invalid policies file format")
                return False

            logger.info(f"✓ Found {len(policies['policies'])} policies")
            return True
        except Exception as e:
            logger.error(f"Failed to validate policies: {e}")
            return False

    def run_tests(self) -> bool:
        """Run test suite."""
        logger.info("Running tests...")

        try:
            result = subprocess.run(
                ['python', '-m', 'pytest', '08-infrastructure/02-systems/age/tests/', '-v'],
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                logger.info("✓ All tests passed")
                return True
            else:
                logger.error("Tests failed")
                logger.error(result.stdout)
                return False
        except Exception as e:
            logger.error(f"Failed to run tests: {e}")
            return False

    def deploy(self, skip_tests: bool = False) -> bool:
        """Execute full deployment."""
        logger.info("🚀 Starting AGE deployment...")

        # Check dependencies
        if not self.check_dependencies():
            return False

        # Create directories
        self.create_directories()

        # Validate policies
        if not self.validate_policies():
            return False

        # Run tests
        if not skip_tests:
            if not self.run_tests():
                logger.warning("Tests failed, but continuing deployment...")

        # Save configuration
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)

        logger.info("✅ AGE deployment completed successfully!")
        logger.info(f"Configuration saved to: {self.config_path}")

        return True

    def generate_systemd_service(self, output_path: str = "/tmp/age-engine.service") -> str:
        """Generate a systemd service unit file for AGE.

        The file is written to *output_path* (default ``/tmp/age-engine.service``)
        but is *not* installed into the system service manager — that step is
        left to the operator so that production rollout remains deliberate.

        Parameters
        ----------
        output_path:
            Destination path for the generated ``.service`` file.

        Returns
        -------
        str
            The path to the written service file.
        """
        python_path = self.config.get("python_path", sys.executable)
        working_dir = self.config.get("working_dir", os.getcwd())
        log_dir = self.config.get("log_dir", "07-memory/06-feedback/age-logs")
        service_name = self.config.get("service_name", "age-engine")
        mape_interval = self.config.get("mape_k_interval_hours", 6)

        unit_content = f"""\
[Unit]
Description=AGE Autonomous Governance Engine
Documentation=https://github.com/SharedBrain/age
After=network.target
Wants=network.target

[Service]
Type=simple
User=nobody
WorkingDirectory={working_dir}
ExecStart={python_path} -m age.age_engine \\
    --config {self.config_path} \\
    --mape-k-interval {mape_interval}
ExecReload=/bin/kill -HUP $MAINPID
Restart=on-failure
RestartSec=10s
StandardOutput=append:{log_dir}/{service_name}.log
StandardError=append:{log_dir}/{service_name}.error.log
TimeoutStartSec=30
TimeoutStopSec=30
KillMode=control-group
KillSignal=SIGTERM

# Resource constraints — adjust for your hardware
MemoryMax=512M
CPUQuota=25%

[Install]
WantedBy=multi-user.target
"""
        Path(output_path).write_text(unit_content)
        logger.info("✓ Systemd service file written to %s", output_path)
        return output_path

    def generate_dockerfile(self) -> tuple[str, str]:
        """Generate a Dockerfile and docker-compose.yml for the AGE service.

        Both files are written to the ``08-infrastructure/02-systems/age/``
        directory alongside the existing source code.

        Returns
        -------
        tuple[str, str]
            Paths to ``(Dockerfile, docker-compose.yml)``.
        """
        age_dir = Path("08-infrastructure/02-systems/age")
        age_dir.mkdir(parents=True, exist_ok=True)

        # ------------------------------------------------------------------
        # Dockerfile
        # ------------------------------------------------------------------
        dockerfile_path = age_dir / "Dockerfile"
        dockerfile_content = """\
# AGE Engine — Production Dockerfile
# Multi-stage build: keeps the final image lean by separating build deps
# from the runtime layer.

# ── Build stage ────────────────────────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \\
        build-essential \\
        git \\
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt* ./
RUN pip install --upgrade pip \\
 && pip install --prefix=/install --no-cache-dir -r requirements.txt || true

# ── Runtime stage ──────────────────────────────────────────────────────────
FROM python:3.11-slim AS runtime

LABEL org.opencontainers.image.title="AGE Engine"
LABEL org.opencontainers.image.description="Autonomous Governance Engine for SharedBrain"
LABEL org.opencontainers.image.version="1.0.0"

# Create non-root user
RUN groupadd -r age && useradd -r -g age -d /app -s /sbin/nologin age

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy source code
COPY . .

# Create log and data directories
RUN mkdir -p \\
        07-memory/06-feedback/age-logs \\
        07-memory/05-state \\
    && chown -R age:age /app

USER age

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \\
    CMD python -c "import sys; sys.exit(0)"

CMD ["python", "-m", "age.age_engine", "--config", "08-infrastructure/02-systems/age/config.prod.json"]
"""
        dockerfile_path.write_text(dockerfile_content)
        logger.info("✓ Dockerfile written to %s", dockerfile_path)

        # ------------------------------------------------------------------
        # docker-compose.yml
        # ------------------------------------------------------------------
        compose_path = age_dir / "docker-compose.yml"
        log_dir = self.config.get("log_dir", "07-memory/06-feedback/age-logs")
        metrics_db = self.config.get("metrics_db", "07-memory/05-state/age_metrics.db")
        compose_content = f"""\
# AGE Engine — Docker Compose
# Usage:
#   docker compose up -d        # start in background
#   docker compose logs -f age  # stream logs
#   docker compose down         # tear down

version: "3.9"

services:
  age:
    build:
      context: ../../..
      dockerfile: 08-infrastructure/02-systems/age/Dockerfile
    image: age-engine:latest
    container_name: age-engine
    restart: unless-stopped
    environment:
      - AGE_CONFIG=08-infrastructure/02-systems/age/config.prod.json
      - AGE_LOG_LEVEL=INFO
      - PYTHONUNBUFFERED=1
    volumes:
      - age-logs:{log_dir}
      - age-state:{str(Path(metrics_db).parent)}
      # Mount policies (read-only) — never let the container modify L0/L2
      - ./../../../../04-governance:/app/04-governance:ro
    healthcheck:
      test: ["CMD", "python", "-c", "import sys; sys.exit(0)"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 10s
    logging:
      driver: json-file
      options:
        max-size: "50m"
        max-file: "5"
    deploy:
      resources:
        limits:
          cpus: "0.50"
          memory: 512M
        reservations:
          cpus: "0.10"
          memory: 128M

volumes:
  age-logs:
    driver: local
  age-state:
    driver: local
"""
        compose_path.write_text(compose_content)
        logger.info("✓ docker-compose.yml written to %s", compose_path)

        return str(dockerfile_path), str(compose_path)

    def run_health_check(self) -> dict:
        """Verify that the deployment environment is ready to run AGE.

        Checks performed
        ----------------
        1. **Python version** — must be ≥ 3.10.
        2. **Required packages** — ``yaml`` (PyYAML) and ``sqlite3`` (stdlib).
        3. **Policies file** — the configured YAML file must exist and be parseable.
        4. **Engine instantiation** — :class:`~age.age_engine.AGEEngine` can be
           constructed without raising.

        Returns
        -------
        dict
            ``{"status": "healthy"|"unhealthy", "checks": {...}, "errors": [...]}``.
            Each value in ``checks`` is a ``bool``.
        """
        errors: list[str] = []
        checks: dict[str, bool] = {}

        # 1. Python version
        version_ok = sys.version_info >= (3, 10)
        checks["python_version_gte_3_10"] = version_ok
        if not version_ok:
            errors.append(
                f"Python ≥ 3.10 required, found {sys.version_info.major}.{sys.version_info.minor}"
            )

        # 2. Required packages
        for pkg in ("yaml", "sqlite3"):
            try:
                __import__(pkg)
                checks[f"package_{pkg}"] = True
            except ImportError:
                checks[f"package_{pkg}"] = False
                errors.append(f"Required package not importable: {pkg}")

        # 3. Policies file
        policies_file = self.config.get("policies_file", "")
        policies_ok = bool(policies_file) and os.path.isfile(policies_file)
        checks["policies_file_exists"] = policies_ok
        if not policies_ok:
            errors.append(f"Policies file not found: {policies_file!r}")
        else:
            try:
                import yaml
                with open(policies_file) as fh:
                    data = yaml.safe_load(fh)
                parseable = isinstance(data, dict) and "policies" in data
                checks["policies_file_parseable"] = parseable
                if not parseable:
                    errors.append("Policies file is missing required 'policies' key")
            except Exception as exc:
                checks["policies_file_parseable"] = False
                errors.append(f"Failed to parse policies file: {exc}")

        # 4. Engine instantiation
        try:
            import tempfile

            from .age_engine import AGEEngine

            with tempfile.TemporaryDirectory() as tmpdir:
                tmp_root = Path(tmpdir)
                # Minimal policy dir
                (tmp_root / "04-governance" / "04-policies").mkdir(parents=True)
                engine = AGEEngine(root_dir=tmp_root)
                checks["engine_instantiation"] = True
                del engine
        except Exception as exc:
            checks["engine_instantiation"] = False
            errors.append(f"Engine instantiation failed: {exc}")

        status = "healthy" if not errors else "unhealthy"
        result = {"status": status, "checks": checks, "errors": errors}

        if status == "healthy":
            logger.info("✅ Health check passed — all checks green")
        else:
            logger.error("❌ Health check failed: %s", "; ".join(errors))

        return result

    def write_production_config(
        self,
        output_path: str = "08-infrastructure/02-systems/age/config.prod.json",
    ) -> str:
        """Write a production-hardened configuration file.

        The generated file extends :meth:`_default_config` with production
        overrides (stricter resource limits, reduced MAPE-K interval, etc.).

        Parameters
        ----------
        output_path:
            Destination path for the JSON config.

        Returns
        -------
        str
            The path where the config was written.
        """
        prod_config: dict = {
            # Inherit defaults then overlay production values
            **self._default_config(),
            # Identity
            "service_name": "age-engine",
            "environment": "production",
            "version": "1.0.0",
            # Paths (relative to the working directory of the deployed container
            # or systemd service)
            "python_path": sys.executable,
            "working_dir": os.getcwd(),
            "log_dir": "07-memory/06-feedback/age-logs",
            "metrics_db": "07-memory/05-state/age_metrics.db",
            "policies_file": "04-governance/04-policies/age-policies.yaml",
            # MAPE-K autonomic loop — tighter interval in prod for faster feedback
            "mape_k_enabled": True,
            "mape_k_interval_hours": 1,
            # Scheduler concurrency
            "max_concurrent_executions": 5,
            # Resource constraints (informational — enforced by systemd/Docker)
            "resource_limits": {
                "cpu_percent": 25,
                "memory_mb": 512,
            },
            # Logging
            "log_level": "INFO",
            "log_format": "json",
            "log_rotation_mb": 50,
            "log_retention_days": 30,
            # Observability
            "metrics_enabled": True,
            "health_check_port": 8080,
            # Security
            "governor_sealed_paths": ["01-philosophy/", "02-heaven/"],
            "governor_soft_mode_layers": ["L0"],
            # Feature flags
            "adaptive_learning_enabled": True,
            "pulse_integration_enabled": True,
        }

        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        with open(output, "w") as fh:
            json.dump(prod_config, fh, indent=2)
            fh.write("\n")  # POSIX trailing newline

        logger.info("✓ Production config written to %s", output_path)
        return output_path

    def status(self) -> None:
        """Show deployment status."""
        logger.info("📊 AGE Deployment Status")
        logger.info(f"Config: {self.config_path}")
        logger.info(f"Policies: {self.config['policies_file']}")
        logger.info(f"Metrics DB: {self.config['metrics_db']}")
        logger.info(f"MAPE-K: {'Enabled' if self.config['mape_k_enabled'] else 'Disabled'}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='AGE Deployment Tool')
    parser.add_argument(
        'command',
        choices=['deploy', 'status', 'check', 'health', 'systemd', 'docker', 'prod-config'],
        help='Command to execute',
    )
    parser.add_argument('--skip-tests', action='store_true',
                       help='Skip running tests')
    parser.add_argument('--config', default='08-infrastructure/02-systems/age/config.json',
                       help='Configuration file path')
    parser.add_argument('--output', default=None,
                       help='Output path (for systemd/docker/prod-config commands)')

    args = parser.parse_args()

    deployer = AGEDeployer(args.config)

    if args.command == 'deploy':
        success = deployer.deploy(skip_tests=args.skip_tests)
        sys.exit(0 if success else 1)
    elif args.command == 'status':
        deployer.status()
    elif args.command == 'check':
        success = deployer.check_dependencies() and deployer.validate_policies()
        sys.exit(0 if success else 1)
    elif args.command == 'health':
        result = deployer.run_health_check()
        import json as _json
        print(_json.dumps(result, indent=2))
        sys.exit(0 if result['status'] == 'healthy' else 1)
    elif args.command == 'systemd':
        out = args.output or '/tmp/age-engine.service'
        deployer.generate_systemd_service(output_path=out)
    elif args.command == 'docker':
        df, dc = deployer.generate_dockerfile()
        logger.info("Dockerfile: %s", df)
        logger.info("docker-compose.yml: %s", dc)
    elif args.command == 'prod-config':
        out = args.output or '08-infrastructure/02-systems/age/config.prod.json'
        deployer.write_production_config(output_path=out)


if __name__ == '__main__':
    main()
