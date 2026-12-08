Run directories are written here. Nothing in this folder is committed: run
artifacts contain per-participant rows (subject ID, diagnosis, age, sex, site),
which would redistribute the source datasets.

Each run gets its own immutable directory:

```
output/runs/<run-id>/
```

recording the effective configuration, library versions, input and source file
hashes, per-stage status, and every table, figure and report the run produced.

A completed run is never edited or partially regenerated. If an input, a
setting or the source code changes, start a new run:

```bash
python main.py --checkpoint 1
python main.py --checkpoint 2 --run-dir output/runs/<run-id>
```

Aggregate-only outputs that are safe to publish are copied to `examples/`.
