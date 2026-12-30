#!/usr/bin/env python3
"""Run a command while holding a lock file: one_at_a_time.py LOCK COMMAND..."""
import fcntl, subprocess, sys
from pathlib import Path

lock = Path(sys.argv[1]); lock.parent.mkdir(parents=True, exist_ok=True)
with open(lock, "w") as held:
    fcntl.flock(held, fcntl.LOCK_EX)
    sys.exit(subprocess.run(sys.argv[2:]).returncode)
