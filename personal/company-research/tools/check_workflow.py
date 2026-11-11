#!/usr/bin/env python3
"""Current issuer-aware workflow checks; isolated fixtures, no live outputs/network/models."""
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parent
checks=[
 [sys.executable,'-m','unittest','discover','-s',str(ROOT),'-p','test_issuer_collectors.py','-v'],
 [sys.executable,'-m','unittest','discover','-s',str(ROOT),'-p','test_report_valuation.py','-v'],
 [sys.executable,str(ROOT/'check_historical_arithmetic.py')],
 [sys.executable,str(ROOT/'test_dynamic_package.py')],
]
for command in checks:
    result=subprocess.run(command,check=False)
    if result.returncode:raise SystemExit(result.returncode)
print('Current workflow routing, source semantics, historical arithmetic, valuation checks and package integrity passed. Live research has separate verification.')
