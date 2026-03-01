import os
import subprocess
from pathlib import Path


class DroneSandboxManager:
    """
    Physical Isolation Manager (Tier B - Docker).
    Handles the lifecycle of Drone containers with strict resource and FS constraints.
    """

    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.image_name = "sharedbrain-drone:latest"

    def build_image(self):
        """Builds the base sandbox image if not exists."""
        dockerfile_path = self.root_dir / "10-support/04-sandbox/Dockerfile"
        print(f"[Sandbox] Building image: {self.image_name}...")
        try:
            subprocess.run(["docker", "build", "-t", self.image_name, "-f", str(dockerfile_path), "."], check=True)
            return True
        except Exception as e:
            print(f"[Sandbox] Build failed: {e}")
            return False

    def run_in_sandbox(self, agent_id: str, command: list[str], env_vars: dict = None) -> str:
        """
        Executes a command inside a physically isolated container.
        - Mounts core as RO
        - Mounts 06-context/10-inbox as RW (specific task window)
        - Enforces resource limits
        """
        # Prepare mounts
        mounts = [
            f"{self.root_dir / '00-origin'}:/app/00-origin:ro",
            f"{self.root_dir / '02-heaven'}:/app/02-heaven:ro",
            f"{self.root_dir / '04-governance'}:/app/04-governance:ro",
            f"{self.root_dir / '08-infrastructure'}:/app/08-infrastructure:ro",
            f"{self.root_dir / '10-support'}:/app/10-support:ro",
            f"{self.root_dir / '06-context/10-inbox'}:/app/task_workspace:rw",
        ]

        docker_cmd = [
            "docker", "run", "--rm",
            "--name", f"drone-{agent_id.replace('@', '').lower()}-{os.getpid()}",
            "--read-only",
            "--tmpfs", "/tmp",
            "--memory", "512m",
            "--cpus", "0.5",
            "--network", "none" # Disable external network by default
        ]

        for m in mounts:
            docker_cmd.extend(["-v", m])

        if env_vars:
            for k, v in env_vars.items():
                docker_cmd.extend(["-e", f"{k}={v}"])

        docker_cmd.append(self.image_name)
        docker_cmd.extend(command)

        try:
            result = subprocess.run(docker_cmd, capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout
            else:
                return f"❌ Sandbox Violation or Failure: {result.stderr}"
        except Exception as e:
            return f"❌ Sandbox Execution Error: {e}"

if __name__ == "__main__":
    # Test stub
    mgr = DroneSandboxManager(Path(os.getcwd()))
    print("Sandbox Manager Initialized.")
