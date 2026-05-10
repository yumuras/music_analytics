import subprocess
from pathlib import Path

from prefect import flow, task

DBT_DIR = Path(__file__).parent.parent / "music_analytics"


@task(log_prints=True)
def dbt_run():
    result = subprocess.run(
        ["uv", "run", "--env-file", ".env", "dbt", "run"],
        cwd=DBT_DIR,
        capture_output=True,
        text=True,
    )
    print(result.stdout)
    if result.returncode != 0:
        raise RuntimeError(result.stderr)


@flow(name="music-analytics-daily", log_prints=True)
def music_analytics():
    dbt_run()


if __name__ == "__main__":
    music_analytics.serve(
        name="daily-run",
        cron="0 9 * * *",  # 毎日 9:00 JST に実行
    )
