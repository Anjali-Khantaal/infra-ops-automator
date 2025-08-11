from typing import Dict, Any, Tuple
from .executors import Executor
from time import sleep

class Actions:
    def __init__(self, executor: Executor, dry_run: bool = False):
        self.exec = executor
        self.dry = dry_run

    def _maybe_sim(self, desc: str) -> Tuple[int, str]:
        if self.dry:
            return 0, f"DRY-RUN: {desc}"
        sleep(0.05)
        return 0, desc

    def drain_node(self, node: Dict[str, Any]) -> Tuple[int, str]:
        # Simulate slurm or kube drain
        return self._maybe_sim(f"drain {node['hostname']}")

    def resume_node(self, node: Dict[str, Any]) -> Tuple[int, str]:
        return self._maybe_sim(f"resume {node['hostname']}")

    def apply_kernel_update(self, node: Dict[str, Any]) -> Tuple[int, str]:
        # In real life: apt/yum/zypper transactions, reboot coordination etc.
        return self._maybe_sim(f"kernel update on {node['hostname']}")

    def reboot_node(self, node: Dict[str, Any]) -> Tuple[int, str]:
        return self._maybe_sim(f"reboot {node['hostname']}")

    def health_check(self, node: Dict[str, Any]) -> Tuple[int, str]:
        return self._maybe_sim(f"health ok on {node['hostname']}")

    def apply_security_patches(self, node: Dict[str, Any], severity: float) -> Tuple[int, str]:
        return self._maybe_sim(f"security patches (sev>={severity}) on {node['hostname']}")

    def reset_gpu(self, node: Dict[str, Any]) -> Tuple[int, str]:
        return self._maybe_sim(f"gpu reset on {node['hostname']}")

    def terraform_apply(self, working_dir: str) -> Tuple[int, str]:
        # If terraform available, could run it; here we simulate
        return self._maybe_sim(f"terraform apply in {working_dir}")
