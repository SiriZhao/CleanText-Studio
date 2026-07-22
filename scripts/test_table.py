from __future__ import annotations

import subprocess
import sys

raise SystemExit(
    subprocess.call(
        [sys.executable, "-m", "pytest", "-q", "--no-cov", "tests/unit/tables", "tests/formula_table"]
    )
)
