import subprocess
import sys


def test_cli_oneshot_runs():
    cp = subprocess.run([sys.executable, "main.py", "--query", "send an email update"], capture_output=True, text=True, check=True)
    assert ("dry_run" in cp.stdout) or ("sent" in cp.stdout)
