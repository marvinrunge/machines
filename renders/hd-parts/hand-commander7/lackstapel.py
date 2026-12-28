"""lackstapel.py [piece,...]   the paint of all pieces, one program after another inside ONE place of the queue; start it only through rad/schwer.py"""
import os, runpy, subprocess, sys, threading
R = "C:/Projekte/machines/renders/hd-parts/rad"; sys.path.insert(0, R); import schwer
one = threading.Lock()


def run(cmd, log=None, env=None, timeout=280):
    with one:
        with open(log or os.devnull, "w", encoding="utf8") as f:
            try: return subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, env={**os.environ, **(env or {})}, timeout=timeout).returncode
            except subprocess.TimeoutExpired: return 124


schwer.run = run; sys.argv = [R + "/einheit.py", "hand-commander7", "lack" + (":" + sys.argv[1] if len(sys.argv) > 1 else "")]; runpy.run_path(R + "/einheit.py", run_name="__main__")
