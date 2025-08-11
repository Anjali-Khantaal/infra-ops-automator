from dataclasses import dataclass
from typing import Dict, Any, List, Optional
import yaml
from pathlib import Path

@dataclass
class Rule:
    event_type: str
    workflow: str
    resource_types: Optional[List[str]]
    any_tags: Optional[List[str]]
    conditions: Dict[str, str]

def _parse_condition(expr: str):
    # Supports simple numeric comparisons like '>=3' or '==1'
    ops = ['>=','<=','>','<','==']
    for op in ops:
        if op in expr:
            val = float(expr.split(op)[1].strip())
            return op, val
    raise ValueError(f"Unsupported condition: {expr}")

def _compare(value: float, op: str, target: float) -> bool:
    if op == '>=': return value >= target
    if op == '<=': return value <= target
    if op == '>': return value > target
    if op == '<': return value < target
    if op == '==': return value == target
    return False

class RuleSet:
    def __init__(self, path: Path):
        self.path = path
        self.rules = self._load()

    def _load(self) -> List[Rule]:
        data = yaml.safe_load(self.path.read_text())
        rules = []
        for item in data.get('workflows', []):
            when = item.get('when', {})
            tf = item.get('target_filter', {})
            rules.append(Rule(
                event_type=when.get('event_type'),
                workflow=item.get('workflow'),
                resource_types=tf.get('resource_types', None),
                any_tags=tf.get('any_tags', None),
                conditions=when.get('conditions', {}),
            ))
        return rules

    def match(self, event: Dict[str, Any]) -> List[Rule]:
        out = []
        for r in self.rules:
            if r.event_type != event['type']:
                continue
            ok = True
            for k, expr in (r.conditions or {}).items():
                if k not in event['payload']:
                    ok = False
                    break
                val = float(event['payload'][k])
                op, target = _parse_condition(expr)
                if not _compare(val, op, target):
                    ok = False
                    break
            if ok:
                out.append(r)
        return out
