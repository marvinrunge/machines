"""Queue for heavy programs (Blender, Godot): one at a time on this computer (16 GB; two filled the page file and the disk, 2026-12-23), whoever asks.
  schwer.py <log or -> <program> <args>...        from Python: schwer.run(cmd, log, env)
The slots are file locks, Windows frees them when a program ends or is killed."""
import msvcrt, os, subprocess, sys, tempfile, time
SLOTS = 1; D = os.path.join(tempfile.gettempdir(), "machines-schwer"); os.makedirs(D, exist_ok=True)


def run(cmd, log=None, env=None, timeout=900):
    fs = [open(os.path.join(D, f"slot{i}"), "a+") for i in range(SLOTS)]; got = None; t0 = time.time()
    while got is None:
        for f in fs:
            try: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); got = f; break
            except OSError: pass
        else:
            time.sleep(1)
            if time.time() - t0 > 3000: raise SystemExit("no free slot for 50 minutes")
    try:
        out = open(log, "w", encoding="utf8") if log else None
        try: return subprocess.run(cmd, stdout=out, stderr=subprocess.STDOUT if out else None, env={**os.environ, **(env or {})}, timeout=timeout).returncode
        except subprocess.TimeoutExpired: return 124
        finally: out and out.close()
    finally:
        got.seek(0); msvcrt.locking(got.fileno(), msvcrt.LK_UNLCK, 1); [f.close() for f in fs]


if __name__ == "__main__": sys.exit(run(sys.argv[2:], None if sys.argv[1] == "-" else sys.argv[1]))
