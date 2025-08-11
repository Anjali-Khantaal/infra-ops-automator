import json
from pathlib import Path
from typing import Dict, Any, List, Tuple
from .audit import Audit
from .inventory import Inventory
from .rules import RuleSet
from .executors import SimExecutor, ShellExecutor
from .actions import Actions
from .workflows import KernelUpdateWorkflow, SecurityPatchWorkflow, GpuEccRemediationWorkflow
from .utils import stable_hash

WORKFLOW_MAP = {
    'KernelUpdateWorkflow': KernelUpdateWorkflow,
    'SecurityPatchWorkflow': SecurityPatchWorkflow,
    'GpuEccRemediationWorkflow': GpuEccRemediationWorkflow,
}

class Engine:
    def __init__(self, config_dir: Path, db_path: Path, dry_run: bool = True):
        self.config_dir = config_dir
        self.db_path = db_path
        self.audit = Audit(db_path)
        self.inventory = Inventory(config_dir / 'inventory.yaml')
        self.rules = RuleSet(config_dir / 'rules.yaml')
        self.exec = SimExecutor()  # default safe
        self.actions = Actions(self.exec, dry_run=dry_run)

    def process_event(self, event: Dict[str, Any]) -> List[Tuple[str, str]]:
        # Persist event
        event_row = dict(event)
        event_row['payload_json'] = json.dumps(event['payload'], sort_keys=True)
        event_id = self.audit.record_event(event_row)
        matches = self.rules.match(event)
        results = []
        for rule in matches:
            targets = self.inventory.filter(resource_types=rule.resource_types, any_tags=rule.any_tags)
            for node in targets:
                idem = stable_hash({'event_id': event_id, 'node_id': node.id, 'workflow': rule.workflow})
                if self.audit.idempotent_exists(idem):
                    results.append(("skipped", f"idempotent: {node.hostname} {rule.workflow}"))
                    continue
                run_id = self.audit.start_run(event_id, node.id, rule.workflow, idem)
                wf_cls = WORKFLOW_MAP.get(rule.workflow)
                if not wf_cls:
                    self.audit.finish_run(run_id, 'fail', f'unknown workflow {rule.workflow}')
                    results.append(("fail", f"unknown workflow {rule.workflow}"))
                    continue
                wf = wf_cls(self.actions, self.audit, run_id)
                try:
                    status, msg = wf.run(node.__dict__, event['payload'])
                    self.audit.finish_run(run_id, status, None if status=='success' else msg)
                except Exception as e:
                    self.audit.finish_run(run_id, 'fail', str(e))
                    status, msg = 'fail', str(e)
                results.append((status, f"{node.hostname}: {msg}"))
        return results
