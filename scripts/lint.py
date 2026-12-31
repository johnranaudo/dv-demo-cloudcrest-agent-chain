#!/usr/bin/env python3
"""SAMPLE DATA. Illustrative scenario, not a real client.

Lint for the demo: Python compiles, JSON and XML parse, and every markdown/JSON
sample file carries the SAMPLE label. Exit 0 if clean.
"""
import glob
import json
import os
import py_compile
import sys
import xml.dom.minidom

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABEL = "SAMPLE DATA"
errors = []

for f in glob.glob(os.path.join(ROOT, "**", "*.py"), recursive=True):
    if "__pycache__" in f:
        continue
    try:
        py_compile.compile(f, doraise=True, quiet=1)
    except py_compile.PyCompileError as e:
        errors.append(f"python: {os.path.relpath(f, ROOT)}: {e.msg}")

for f in glob.glob(os.path.join(ROOT, "**", "*.json"), recursive=True):
    if "runs-archive" in f:
        continue
    try:
        json.load(open(f, encoding="utf-8"))
    except Exception as e:
        errors.append(f"json: {os.path.relpath(f, ROOT)}: {e}")

for f in glob.glob(os.path.join(ROOT, "sfdx*", "**", "*.xml"), recursive=True):
    try:
        xml.dom.minidom.parse(f)
    except Exception as e:
        errors.append(f"xml: {os.path.relpath(f, ROOT)}: {e}")

for sub in ["sample-data", "inputs", "approved", "gates", "agents", "slack/templates"]:
    for f in glob.glob(os.path.join(ROOT, sub, "*")):
        if os.path.isfile(f) and f.endswith((".md", ".json", ".csv")):
            if LABEL not in open(f, encoding="utf-8").read():
                errors.append(f"label: {os.path.relpath(f, ROOT)} has no SAMPLE DATA label")

for e in errors:
    print("FAIL", e)
print(f"lint: {'clean' if not errors else str(len(errors)) + ' problem(s)'}")
sys.exit(1 if errors else 0)
