from pathlib import Path
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

def make_reports(db_path: Path, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(db_path))

    # 1) Events by type
    df_e = pd.read_sql_query("SELECT event_type, COUNT(*) as cnt FROM events GROUP BY event_type ORDER BY cnt DESC", con)
    plt.figure()
    df_e.plot(kind='bar', x='event_type', y='cnt', legend=False, title='Events by Type')
    plt.tight_layout()
    plt.savefig(out_dir / 'events_by_type.png')
    plt.close()

    # 2) Runs by workflow and status
    df_r = pd.read_sql_query("SELECT workflow, status, COUNT(*) as cnt FROM runs GROUP BY workflow, status", con)
    pivot = df_r.pivot(index='workflow', columns='status', values='cnt').fillna(0)
    plt.figure()
    pivot.plot(kind='bar', title='Run Outcomes by Workflow')
    plt.tight_layout()
    plt.savefig(out_dir / 'runs_by_workflow.png')
    plt.close()

    # 3) Average duration
    df_d = pd.read_sql_query("SELECT workflow, started_at, finished_at FROM runs WHERE finished_at IS NOT NULL", con, parse_dates=['started_at','finished_at'])
    if not df_d.empty:
        df_d['duration_s'] = (df_d['finished_at'] - df_d['started_at']).dt.total_seconds()
        avg = df_d.groupby('workflow')['duration_s'].mean().reset_index()
        plt.figure()
        avg.plot(kind='bar', x='workflow', y='duration_s', legend=False, title='Average Run Duration (s)')
        plt.tight_layout()
        plt.savefig(out_dir / 'avg_duration.png')
        plt.close()

    con.close()
