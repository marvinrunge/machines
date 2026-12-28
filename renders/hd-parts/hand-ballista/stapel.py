"""stapel.py <script and its arguments> [+ <script ...>]...   several short runs one after the other in ONE place of the queue; start it through rad/schwer.py, never by itself (limit 900 s in all)
The scripts' own calls of schwer.run then run at once, one at a time. "blender:<script>" runs a Blender script."""
import os, runpy, subprocess, sys, threading, time
H = "C:/Projekte/machines/renders/hd-parts/"; os.chdir(H); sys.path.insert(0, H + "rad"); import schwer
one = threading.Lock()


def run(cmd, log=None, env=None, timeout=400):
    with one:
        t = time.time(); out = open(log, "w", encoding="utf8") if log else None
        try: c = subprocess.run(cmd, stdout=out, stderr=subprocess.STDOUT if out else None, env={**os.environ, **(env or {})}, timeout=timeout).returncode
        except subprocess.TimeoutExpired: c = 124
        finally: out and out.close()
        print("  ", os.path.basename(log or "-"), round(time.time() - t), "s", flush=True); return c


schwer.run = run; a = sys.argv[1:]; jobs = [[]]
for x in a: jobs.append([]) if x == "+" else jobs[-1].append(x)
for j in jobs:
    print(">", *j, flush=True)
    if j[0].startswith("blender:"): run(["C:/Program Files/Blender Foundation/Blender 5.2/blender.exe", "-b", "--factory-startup", "-P", j[0][8:], "--", *j[1:]], "hand-ballista/log/stapel-" + os.path.basename(j[-4] if len(j) > 4 else j[0]) .replace(":", "") + ".log"); continue
    sys.argv = j; sys.path.insert(0, os.path.dirname(H + j[0]))
    try: runpy.run_path(j[0], run_name="__main__")
    except SystemExit as e:
        if e.code: print("STOPPED", e.code); sys.exit(1)
print("ENDE", flush=True)
