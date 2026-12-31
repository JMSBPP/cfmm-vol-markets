"""Thin shim: worker_income runs use the SAME validated engine as firm_profit.

Single codebase lives in ../../firm_profit/tasks_automation_reinstatement/
(model.py, kernel.py, calibrate.py, runner.py).  This shim only re-exports the
runner so `python3 runner.py` works from this directory too; run artifacts are
written into THIS directory's runs/ by the shared runner (BRANCH_DIRS).
See DESCRIPTION.md (code layout).
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(
    os.path.dirname(__file__), "..", "..", "firm_profit",
    "tasks_automation_reinstatement")))

from runner import main  # noqa: E402

if __name__ == "__main__":
    main()
