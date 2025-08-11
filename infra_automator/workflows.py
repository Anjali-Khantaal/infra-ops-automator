from typing import Dict, Any, List, Tuple
from .actions import Actions

class Workflow:
    name = "Workflow"
    def __init__(self, actions: Actions, audit, run_id: int):
        self.a = actions
        self.audit = audit
        self.run_id = run_id

    def _record(self, order: int, action_name: str, status: str, output: str):
        self.audit.record_action(self.run_id, order, action_name, status, output)

    def run(self, node: Dict[str, Any], payload: Dict[str, Any]) -> Tuple[str, str]:
        raise NotImplementedError

class KernelUpdateWorkflow(Workflow):
    name = "KernelUpdateWorkflow"
    def run(self, node, payload):
        order = 0
        rc, out = self.a.drain_node(node); self._record(order:=order+1, "drain_node", "success" if rc==0 else "fail", out)
        rc, out = self.a.apply_kernel_update(node); self._record(order:=order+1, "apply_kernel_update", "success" if rc==0 else "fail", out)
        rc, out = self.a.reboot_node(node); self._record(order:=order+1, "reboot_node", "success" if rc==0 else "fail", out)
        rc, out = self.a.health_check(node); self._record(order:=order+1, "health_check", "success" if rc==0 else "fail", out)
        rc, out = self.a.resume_node(node); self._record(order:=order+1, "resume_node", "success" if rc==0 else "fail", out)
        return ("success", "kernel updated and node resumed")

class SecurityPatchWorkflow(Workflow):
    name = "SecurityPatchWorkflow"
    def run(self, node, payload):
        sev = float(payload.get("cvss", 7.0))
        order = 0
        rc, out = self.a.drain_node(node); self._record(order:=order+1, "drain_node", "success" if rc==0 else "fail", out)
        rc, out = self.a.apply_security_patches(node, sev); self._record(order:=order+1, "apply_security_patches", "success" if rc==0 else "fail", out)
        rc, out = self.a.health_check(node); self._record(order:=order+1, "health_check", "success" if rc==0 else "fail", out)
        rc, out = self.a.resume_node(node); self._record(order:=order+1, "resume_node", "success" if rc==0 else "fail", out)
        return ("success", "security patches applied")

class GpuEccRemediationWorkflow(Workflow):
    name = "GpuEccRemediationWorkflow"
    def run(self, node, payload):
        order = 0
        rc, out = self.a.drain_node(node); self._record(order:=order+1, "drain_node", "success" if rc==0 else "fail", out)
        rc, out = self.a.reset_gpu(node); self._record(order:=order+1, "reset_gpu", "success" if rc==0 else "fail", out)
        rc, out = self.a.health_check(node); self._record(order:=order+1, "health_check", "success" if rc==0 else "fail", out)
        rc, out = self.a.resume_node(node); self._record(order:=order+1, "resume_node", "success" if rc==0 else "fail", out)
        return ("success", "gpu reset and node resumed")
