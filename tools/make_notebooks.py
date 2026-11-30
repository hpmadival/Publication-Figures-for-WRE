"""Turns the lesson source files (percent format) into Colab notebooks in notebooks/."""
import glob, os, re, sys
import nbformat as nbf

REPO = "hpmadival/Publication-Figures-for-WRE"
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "lesson-sources")
OUT = os.path.join(HERE, "..", "notebooks")

SETUP = '''# Setup cell: run this first (about 1 minute in Colab).
import os, sys, shutil, urllib.request, warnings
warnings.filterwarnings("ignore")
if "google.colab" in sys.modules:   # install the mapping tools that Colab does not have
    os.system("pip -q install cartopy rasterio pysheds matplotlib-scalebar mapclassify cmcrameri colorspacious > /dev/null 2>&1")

RAW = "https://raw.githubusercontent.com/%s/main/"
DATA = os.environ.get("COURSE_DATA", RAW + "data/")          # where the course data are
if os.environ.get("COURSE_FIGKIT"):
    shutil.copy(os.environ["COURSE_FIGKIT"], "figkit.py")
elif not os.path.exists("figkit.py"):
    urllib.request.urlretrieve(RAW + "figkit.py", "figkit.py")  # our small helper module (Lesson 0)

import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
import figkit as fk
from figkit import SINGLE, ONE_HALF, DOUBLE, COLOURS

fk.install_times_new_roman()
fk.pub_style()
print("Ready. Data folder:", DATA)''' % REPO


def parse(path):
    text = open(path, encoding="utf-8").read()
    parts = re.split(r"^# %%(.*)$", text, flags=re.M)
    cells = []
    for i in range(1, len(parts), 2):
        kind, body = parts[i].strip(), parts[i + 1].strip("\n")
        if kind == "[markdown]":
            body = "\n".join(l[2:] if l.startswith("# ") else l.lstrip("#") for l in body.splitlines())
            cells.append(nbf.v4.new_markdown_cell(body.strip()))
        elif body.strip():
            cells.append(nbf.v4.new_code_cell(body.strip()))
    return cells


def build(path):
    name = os.path.basename(path).replace(".py", ".ipynb")
    cells = parse(path)
    badge = (f"[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]"
             f"(https://colab.research.google.com/github/{REPO}/blob/main/notebooks/{name})")
    first = cells[0]
    first.source = first.source.replace("\n", "\n\n" + badge + "\n", 1) if "\n" in first.source else first.source + "\n\n" + badge
    cells.insert(1, nbf.v4.new_code_cell(SETUP))
    nb = nbf.v4.new_notebook(cells=cells)
    nb.metadata = {"colab": {"provenance": [], "toc_visible": True},
                   "kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"}}
    os.makedirs(OUT, exist_ok=True)
    nbf.write(nb, os.path.join(OUT, name))
    return name


if __name__ == "__main__":
    files = sorted(glob.glob(SRC + "/*.py")) if len(sys.argv) < 2 else sys.argv[1:]
    for f in files:
        print("built", build(f))
