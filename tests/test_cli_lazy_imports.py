"""The module CLI must remain available without loading solver stacks."""

import subprocess
import sys


def test_module_help():
    result = subprocess.run(
        [sys.executable, "-m", "phc2d", "--help"], capture_output=True, text=True, check=True
    )
    assert "usage: phc2d" in result.stdout


def test_importing_cli_is_lightweight():
    code = (
        "import sys, phc2d.cli; "
        "assert not {'torch', 'h5py', 'meep', 'mpb'}.intersection(sys.modules)"
    )
    subprocess.run([sys.executable, "-c", code], check=True)
