# -*- coding: utf-8 -*-
import os, sys, subprocess

if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

base_dir = os.path.dirname(os.path.abspath(__file__))
sources_dir = os.path.join(base_dir, "sources")
script_path = os.path.join(sources_dir, "build_all_sessions.py")

print("Building all 12 PoulStar Term 1 PDFs...")
res = subprocess.run([sys.executable, script_path, *sys.argv[1:]], cwd=os.path.dirname(base_dir))
sys.exit(res.returncode)
