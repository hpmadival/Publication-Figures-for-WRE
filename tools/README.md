# Tools for maintaining the course

- `lesson-sources/`: the lessons as plain Python files (percent format). Edit these, not the notebooks.
- `make_notebooks.py`: builds the Colab notebooks in `notebooks/` (adds the Colab button and the setup cell).

To test every notebook on your own computer with the local data:

```
python tools/make_notebooks.py
COURSE_DATA=$PWD/data/ COURSE_FIGKIT=$PWD/figkit.py jupyter nbconvert --to notebook --execute notebooks/*.ipynb --output-dir /tmp/check
```

Set `COURSE_DEM` to a local GeoTIFF to test the DEM lessons without internet access.
