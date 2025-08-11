#!/usr/bin/env python3
import argparse, json, random
from pathlib import Path
from datetime import datetime
from infra_automator.engine import Engine
from infra_automator.visualize import make_reports

def random_event():
    etype = random.choice(["KERNEL_UPDATE_AVAILABLE","CVE_ALERT","GPU_ECC_ERROR"])
    if etype == "KERNEL_UPDATE_AVAILABLE":
        payload = {"severity": random.choice([1,2,3,4,5])}
    elif etype == "CVE_ALERT":
        payload = {"cvss": round(random.uniform(7.0, 10.0), 1)}
    else:
        payload = {"count": random.randint(1, 5)}
    return {
        "type": etype,
        "timestamp": datetime.utcnow().isoformat(),
        "source": "simulator",
        "payload": payload
    }

def main():
    ap = argparse.ArgumentParser(description="Event-driven ops automator (simulation-friendly)")
    ap.add_argument('--config', default='config', help='config directory')
    ap.add_argument('--db', default='audit.db', help='sqlite db path')
    sub = ap.add_subparsers(dest='cmd', required=True)

    s_sim = sub.add_parser('simulate', help='emit N random events and process them')
    s_sim.add_argument('--n', type=int, default=20)
    s_sim.add_argument('--dry-run', action='store_true')

    s_ing = sub.add_parser('ingest', help='ingest a single event json file')
    s_ing.add_argument('file')
    s_ing.add_argument('--dry-run', action='store_true')

    s_viz = sub.add_parser('visualize', help='generate charts into reports/')
    s_viz.add_argument('--out', default='reports')

    args = ap.parse_args()
    config_dir = Path(args.config)
    db_path = Path(args.db)

    if args.cmd in ('simulate','ingest'):
        engine = Engine(config_dir, db_path, dry_run=args.dry_run)
        if args.cmd == 'simulate':
            for _ in range(args.n):
                ev = random_event()
                engine.process_event(ev)
        else:
            ev = json.loads(Path(args.file).read_text())
            engine.process_event(ev)
    elif args.cmd == 'visualize':
        make_reports(db_path, Path(args.out))

if __name__ == '__main__':
    main()
