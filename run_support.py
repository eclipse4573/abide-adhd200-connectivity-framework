"""Immutable run records and dependency checks; no network operations."""
from pathlib import Path
from datetime import datetime, timezone
from dataclasses import asdict
import hashlib
import importlib.metadata
import json
import platform
import argparse

ROOT = Path(__file__).resolve().parent


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, default=str, allow_nan=False), encoding='utf-8')


def create_run(cfg):
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    run = Path(cfg.RESULT_DIR) / 'runs' / stamp
    run.mkdir(parents=True, exist_ok=False)
    versions = {}
    for package in ('numpy', 'pandas', 'scipy', 'scikit-learn', 'nibabel', 'statsmodels', 'matplotlib'):
        versions[package] = importlib.metadata.version(package)
    write_json(run / 'run_manifest.json', dict(run_id=stamp, created_utc=stamp,
        config=asdict(cfg), python=platform.python_version(), versions=versions,
        source_hashes={str(p): sha(p) for p in ROOT.glob('*.py')}, stages={}, artifacts={}, inputs={}))
    return run


def manifest(run):
    return json.loads((Path(run) / 'run_manifest.json').read_text(encoding='utf-8'))


def verify_run(run, cfg, dependencies=()):
    m = manifest(run)
    if m['config'] != json.loads(json.dumps(asdict(cfg), default=str)):
        raise ValueError('Effective config changed: start a new run.')
    for p, digest in {**m['source_hashes'], **m['inputs']}.items():
        if not Path(p).is_file() or sha(p) != digest:
            raise ValueError(f'Changed/missing source input: {p}; start a new run.')
    for stage in dependencies:
        if m['stages'].get(stage, {}).get('status') != 'complete':
            raise ValueError(f'Required stage {stage} is not complete.')
    for name, digest in m['artifacts'].items():
        if sha(Path(run) / name) != digest:
            raise ValueError(f'Stale or altered artifact: {name}')
    return m


def record_inputs(run, paths):
    m = manifest(run)
    m['inputs'].update({str(Path(p).resolve()): sha(p) for p in paths})
    write_json(Path(run) / 'run_manifest.json', m)


def finish(run, stage, status='complete', error=None):
    m = manifest(run)
    m['stages'][stage] = dict(status=status, error=error, utc=datetime.now(timezone.utc).isoformat())
    m['artifacts'] = {str(p.relative_to(run)): sha(p) for p in Path(run).rglob('*')
                      if p.is_file() and p.name != 'run_manifest.json'}
    write_json(Path(run) / 'run_manifest.json', m)


def stage_cli(stage, function, dependencies=()):
    from config import Config
    parser = argparse.ArgumentParser()
    parser.add_argument('--run-dir', required=True, type=Path)
    args = parser.parse_args()
    cfg = Config()
    verify_run(args.run_dir, cfg, dependencies)
    if stage in manifest(args.run_dir)['stages']:
        raise SystemExit('Stage already attempted; start a new run to preserve the record.')
    try:
        function(args.run_dir, cfg)
        finish(args.run_dir, stage)
    except Exception as exc:
        finish(args.run_dir, stage, 'failed', str(exc))
        raise
