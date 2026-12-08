"""Offline source-bound browser capture; dependencies are caller-provisioned."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

from origami_cad.look_checks import LookError, _file, _json, _source_blanks, prepare_job


def run_look(repo_root, output_dir, browser_cache, sheet, cancel=None):
    """Return machine evidence; never install dependencies or fetch a URL."""
    try:
        from origami_cad.artifact_validation import validate
    except ModuleNotFoundError as error:
        if error.name != 'origami_cad.artifact_validation':
            raise
        raise LookError('LOOK: NOT RUN — artifact validation runtime unavailable', 2) from error
    else:
        failures = validate(repo_root, output_dir)
        if failures:
            raise LookError('artifact validation: ' + '; '.join(failures))
    job = prepare_job(repo_root, output_dir, sheet)
    cache = Path(browser_cache).resolve()
    node = shutil.which('node')
    if not node or not (cache / 'node_modules/playwright').is_dir():
        raise LookError('LOOK: NOT RUN — Node or cached Playwright unavailable', 2)
    job['browser_cache'] = str(cache)
    script = Path(repo_root).resolve() / 'scripts/capture-viewer.cjs'
    if not script.is_file():
        raise LookError('LOOK: NOT RUN — capture runtime unavailable', 2)
    process = None
    try:
        process = subprocess.Popen(
            [node, str(script)], stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        deadline, pending_input = time.monotonic() + 180, json.dumps(job, allow_nan=False)
        while True:
            if cancel is not None and cancel.is_set():
                process.terminate()
                try:
                    process.communicate(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.communicate()
                # Destinations were required to be new; remove only this request's evidence.
                for target in (Path(sheet), Path(sheet).with_suffix('.json')):
                    if target.is_file() and not target.is_symlink():
                        target.unlink()
                raise LookError('look: operation cancelled; no evidence published')
            if time.monotonic() >= deadline:
                process.terminate()
                try:
                    process.communicate(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.communicate()
                raise LookError('LOOK: NOT RUN — capture runtime timed out', 2)
            try:
                stdout, stderr = process.communicate(input=pending_input, timeout=0.1)
                break
            except subprocess.TimeoutExpired:
                pending_input = None
        result = subprocess.CompletedProcess([node, str(script)], process.returncode, stdout, stderr)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise LookError(f'LOOK: NOT RUN — capture runtime failed: {error}', 2) from error
    finally:
        if process is not None:
            if process.poll() is None:
                process.kill()
                process.wait()
            for stream in (process.stdin, process.stdout, process.stderr):
                stream.close()
    if result.returncode:
        raise LookError(result.stderr.strip() or 'look: browser capture failed',
                        2 if result.returncode == 2 else 1)
    try:
        evidence = json.loads(result.stdout)
    except ValueError as error:
        raise LookError('look: invalid capture process response') from error
    sheet_path = Path(sheet)
    if not evidence.get('ok') or not sheet_path.is_file() or sheet_path.read_bytes()[:8] != b'\x89PNG\r\n\x1a\n':
        raise LookError('look: capture did not produce a valid PNG')
    return evidence


def capture_look(repo, output, browser_cache, sheet, cancel=None):
    """Shared MCP boundary; capture errors retain their machine/dependency code."""
    return run_look(repo, output, browser_cache, sheet, cancel=cancel)


def main(argv=None):
    parser = argparse.ArgumentParser(description='Capture source-bound offline fold evidence')
    for name in ('repo-root', 'output-dir', 'browser-cache', 'sheet'):
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args(argv)
    try:
        result = run_look(args.repo_root, args.output_dir, args.browser_cache, args.sheet)
    except (LookError, OSError, TypeError) as error:
        print(str(error), file=sys.stderr)
        return error.code if isinstance(error, LookError) else 1
    print(json.dumps(result, allow_nan=False))
    return 0
