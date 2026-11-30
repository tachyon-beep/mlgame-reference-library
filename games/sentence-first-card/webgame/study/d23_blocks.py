"""Run the remaining registered games in order, at most four live games at once."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from .d23_pilot import schedule
from .d23_report import audit


def run(index, condition, root):
    directory = root / f"game-{index:02}"
    if directory.exists():
        raise FileExistsError(f"Keep the original attempt intact: {directory}")
    started = time.monotonic()
    print(f"Starting game {index:02} on deal {condition['block']}", flush=True)
    log = root / f"game-{index:02}.log"
    with log.open("x") as stream:
        proc = subprocess.run(
            [sys.executable, "-m", "webgame.study.d23_pilot",
             "--game", str(index), "--output", str(directory)],
            env={**os.environ, "SENTENCE_FIRST_EDITION": condition["edition"]},
            stdout=stream, stderr=subprocess.STDOUT,
        )
    receipt_path = directory / "status.json"
    receipt = json.loads(receipt_path.read_text()) if receipt_path.exists() else {}
    print(f"Game {index:02}: {receipt.get('status', 'missing receipt')}, "
          f"exit {proc.returncode}, elapsed {time.monotonic() - started:.1f}s, "
          f"{receipt.get('reason', '')}", flush=True)
    return proc.returncode


def blocks(first, last, root, output):
    root.mkdir(parents=True, exist_ok=True)
    assigned = list(enumerate(schedule(), 1))
    for block in range(first, last + 1):
        group = [(i, row) for i, row in assigned if row['block'] == block]
        if any((root / f"game-{i:02}").exists() for i, _ in group):
            raise ValueError(f"Block {block} already contains a registered attempt")
        with ThreadPoolExecutor(max_workers=4) as workers:
            jobs = [workers.submit(run, i, row, root) for i, row in group]
            codes = [job.result() for job in jobs]
        report = audit(root, output)
        print(f"Block {block} audited: {report['blocks'][block - 1]}, {codes}", flush=True)
        if any(codes) or not report['blocks'][block - 1]['same_deal_confirmed']:
            raise RuntimeError("Review the recorded receipts before launching another block")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("first", type=int, choices=range(1, 5))
    p.add_argument("last", type=int, choices=range(1, 5))
    p.add_argument("--root", type=Path, default=Path("var/d23-pilot"))
    p.add_argument("--output", type=Path, default=Path("webgame/study/d23-results"))
    a = p.parse_args()
    if a.first > a.last:
        p.error("Use an ascending block range")
    blocks(a.first, a.last, a.root, a.output)
