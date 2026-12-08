import os
import sys
import shutil
import subprocess
import tempfile
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path("/opt/rental_project")

load_dotenv(PROJECT_ROOT / ".env")


def run_task(task_name):
    if task_name == "extract":
        subprocess.run(
            [
                sys.executable,
                str(PROJECT_ROOT / "scripts/extract_rentcast.py")
            ],
            cwd=PROJECT_ROOT,
            check=True
        )
        return

    if task_name not in ("load", "dbt"):
        raise ValueError(f"Unknown task: {task_name}")

    with tempfile.TemporaryDirectory(
        prefix="rental_credentials_"
    ) as temp_dir:

        source_key = PROJECT_ROOT / os.environ[
            "SNOWFLAKE_PRIVATE_KEY_PATH"
        ]

        secure_key = Path(temp_dir) / "rsa_key.p8"

        shutil.copyfile(source_key, secure_key)
        secure_key.chmod(0o600)

        task_env = os.environ.copy()
        task_env["SNOWFLAKE_PRIVATE_KEY_PATH"] = str(
            secure_key
        )

        if task_name == "load":
            command = [
                sys.executable,
                str(PROJECT_ROOT / "scripts/load_snowflake.py")
            ]

        else:
            command = [
                "dbt",
                "build",
                "--project-dir",
                str(PROJECT_ROOT / "dbt_project"),
                "--profiles-dir",
                str(
                    PROJECT_ROOT
                    / "airflow/include/dbt_profiles"
                )
            ]

        subprocess.run(
            command,
            cwd=PROJECT_ROOT,
            env=task_env,
            check=True
        )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise ValueError(
            "Usage: run_pipeline_task.py extract|load|dbt"
        )

    run_task(sys.argv[1])
