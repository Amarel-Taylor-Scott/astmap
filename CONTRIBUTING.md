# Contributing

Thanks for helping improve **astmap**!

## Dev setup

```bash
pip install -e ".[dev]"
pytest -q                    # runs fully offline (builds temp fixture trees)
```

## Where things live

- **Model** -> `astmap/model.py`
- **Scanning / ast extraction** -> `astmap/scan.py`
- **Renderers (json/md/mermaid)** -> `astmap/render.py`
- **CLI** -> `astmap/cli.py`

Keep it **dependency-free** and **deterministic** — parsing only, never importing
or executing scanned code.

## Quality bar

- Add/extend tests in `tests/` (build a temp fixture tree); `pytest -q` passes.
- `python -m compileall astmap` is clean.
