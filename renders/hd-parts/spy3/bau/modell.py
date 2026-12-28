import sys, runpy; i = sys.argv.index("--"); sys.argv[i + 1:] = ["3", *sys.argv[i + 1:]]; runpy.run_path("C:/Projekte/machines/renders/hd-parts/rad/spaeher.py", run_name="__main__")
