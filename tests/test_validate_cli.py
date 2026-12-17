import subprocess
import sys

from conftest import BAD, ROOT

SCRIPT = ROOT / "scripts" / "validate.py"


def cli(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, cwd=ROOT)


def test_default_run_validates_examples_and_conforms():
    r = cli()
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Conforms: True" in r.stdout
    assert "Warning" in r.stdout  # the deliberately unmitigated risk is reported


def test_bad_data_exits_nonzero():
    r = cli(str(BAD))
    assert r.returncode == 1
    assert "Conforms: False" in r.stdout
