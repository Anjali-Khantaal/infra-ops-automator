# infra-ops-automator

A small, **event‑driven automation & orchestration** demo focused on day‑to‑day Batch/Linux HPC operations.  
It ingests ops events (e.g., kernel updates, CVE alerts, GPU ECC errors), maps them to **declarative YAML rules**, runs **idempotent workflows** across a heterogeneous inventory (bare metal, GPUs, containers, cloud), and logs everything to **SQLite** for **auditable** post‑hoc **visualizations**.

> Goal: show how to move from ad‑hoc scripts to a maintainable, testable automation pattern that scales in complexity and scope.

## Why this project?
- **Event‑driven**: reacts to ops signals instead of polling.
- **Declarative**: rules and inventory in YAML, easy to evolve.
- **Idempotent**: safe re‑runs; no double‑patching a node.
- **Heterogeneous**: targets baremetal, GPUs, containers, cloud.
- **Observability**: every step captured in SQLite and visualized.
- **Pluggable**: swap the executor to use real shells, or wire optional tools (e.g., Terraform) behind an action.

## Architecture (short)
```
           +---------------------+
event ---> |  Rule Engine (YAML) | --+--> Workflow (KernelUpdate/SecurityPatch/GPU ECC)
           +---------------------+   |       |
                                      |       v
                                      |   Actions (drain, patch, reboot, resume, terraform)
                                      |       |
                                      +----> Executor (Sim/Shell) ---> Systems
                                                |
                                      +---- Audit (SQLite) -----> Visualize (Matplotlib)
```

## Quickstart
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1) Simulate events and process them (safe: dry-run by default in Engine)
python ops.py simulate --n 30 --dry-run

# 2) Generate charts into ./reports
python ops.py visualize --out reports
```

Artifacts will appear as:
- `audit.db` – run/event/action audit log (SQLite)
- `reports/events_by_type.png`
- `reports/runs_by_workflow.png`
- `reports/avg_duration.png`

## Visual snapshots
Charts are in `reports/`. Regenerate them with:
```bash
python ops.py visualize --out reports
```
![Events by Type](reports/events_by_type.png)

![Run Outcomes by Workflow](reports/runs_by_workflow.png)

![Average Run Duration (s)](reports/avg_duration.png)
  

## Configuration
- `config/inventory.yaml` – nodes with `resource_type`, `tags`, etc.
- `config/rules.yaml` – maps `event_type` + conditions to a workflow and target filter.

Example rule snippet:
```yaml
- when:
    event_type: "CVE_ALERT"
    conditions:
      cvss: ">=9.0"
  target_filter:
    any_tags: ["prod"]
  workflow: "SecurityPatchWorkflow"
```

## License
MIT
