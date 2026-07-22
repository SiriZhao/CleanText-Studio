from __future__ import annotations

import subprocess
import sys

raise SystemExit(
    subprocess.call(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "--no-cov",
            "tests/integration/test_math_docx_export.py",
            "tests/integration/test_v131_docx_and_tables.py",
            "tests/formula_table",
        ]
    )
)
