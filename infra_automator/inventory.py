from dataclasses import dataclass, field
from typing import List, Dict, Any
import yaml
from pathlib import Path

@dataclass
class Node:
    id: str
    hostname: str
    resource_type: str
    tags: List[str] = field(default_factory=list)
    os: str = "linux"
    kernel: str = ""
    state: str = "ready"

class Inventory:
    def __init__(self, path: Path):
        self.path = path
        self.nodes = self._load()

    def _load(self) -> Dict[str, Node]:
        data = yaml.safe_load(self.path.read_text())
        nodes = {}
        for it in data.get("nodes", []):
            node = Node(
                id=str(it["id"]),
                hostname=it["hostname"],
                resource_type=it.get("resource_type", "baremetal"),
                tags=it.get("tags", []),
                os=it.get("os", "linux"),
                kernel=it.get("kernel", ""),
                state=it.get("state", "ready"),
            )
            nodes[node.id] = node
        return nodes

    def filter(self, resource_types=None, any_tags=None):
        result = list(self.nodes.values())
        if resource_types:
            result = [n for n in result if n.resource_type in resource_types]
        if any_tags:
            result = [n for n in result if any(t in n.tags for t in any_tags)]
        return result
