"""Run both locked stages through the extracted standard-library demo distribution."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ARCHIVE = "917a9e4d0c35a7633870534a2f8387f1dbca54c6576b964e29854c8ad7c69857"
PACK = "experiments/middle_v5/results/policies.json"
GRID = {"rookie": (0, 18, 35), "veteran": (35, 68, 100)}
TUNING, QUALIFY = 901470000, 912580000


def read(path):
    return json.loads(path.read_text())


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")


def command(cwd, *args):
    return subprocess.run([sys.executable, *map(str, args)], cwd=cwd, check=True,
                          stdout=subprocess.PIPE, text=True).stdout


def select(counts):
    goal = 128
    points = sorted(counts)
    for x in points:
        if counts[x] == goal:
            return x
    for a, b in zip(points, points[1:]):
        if min(counts[a], counts[b]) < goal < max(counts[a], counts[b]):
            continuous = a + Fraction((b-a) * (goal-counts[a]), counts[b]-counts[a])
            return math.floor(continuous + Fraction(1, 2))
    return min(points, key=lambda x: (abs(counts[x] - goal), x))


def weights(out, scale):
    return out / f"veteran-{scale / 100:.2f}.json"


def make_weights(app, out, scale):
    info = json.loads(command(app, "scale_checkpoint.py", PACK, "--policy-key", "veteran",
                              "--scale", f"{scale / 100:.2f}", "--output", weights(out, scale)))
    assert info["output_file_sha256"] == hashlib.sha256(weights(out, scale).read_bytes()).hexdigest()


def options(out, player, scale):
    return ["--reference-checkpoint", PACK, "--reference-key", player, "--add-opponent", "Target", weights(out, scale)]


def measure(job):
    app, out, player, scale, first, n = job
    report = json.loads(command(app, "demo.py", *options(out, player, scale), "--calibrate", "Target",
                                "--seed", first, "--seeds", n, "--target-band", ".21", ".29"))
    assert report["pooled"]["games"] == 2*n and report["last_seed"] == first+n-1
    assert report["policies"]["reference"]["key"] == player
    for seat in report["by_reference_seat"].values():
        assert seat["wins"] + seat["draws"] + seat["losses"] == n
    return (player, scale), report


def batch(app, out, scales, first, n, workers):
    for scale in sorted({s for values in scales.values() for s in values}):
        make_weights(app, out, scale)
    jobs = [(app, out, player, s, first, n) for player, values in scales.items() for s in sorted(set(values))]
    with ThreadPoolExecutor(workers) as pool:
        return dict(pool.map(measure, jobs))


def fixture(app, out, scale, report, tmp):
    replay_path = tmp / "fixture.json"
    command(app, "demo.py", *options(out, "veteran", scale), "--play", "Target", "--seed", QUALIFY,
            "--reference-side", 0, "--output", replay_path)
    verified = command(app, "demo.py", "--verify", replay_path).strip()
    replay = read(replay_path)
    expected = report["example"]
    final = replay["decisions"][-1]["state"]
    winner = {None: None, 0: "reference", 1: "opponent"}[final["winner"]]
    assert final["done"] and winner == expected["winner"] and final["reason"] == expected["reason"]
    assert final["round"] == expected["rounds"] and len(replay["decisions"]) == expected["decisions"]
    identities = []
    for raw, role in zip(replay["weights"], ("reference", "Target")):
        desc = {"type": "linear", "weights": list(map(float, raw))}
        digest = hashlib.sha256(json.dumps(desc, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        assert digest == report["policies"][role]["model_sha256"]
        identities.append(digest)
    return {"first_action": replay["decisions"][0]["event"]["text"], "example": expected,
            "west_east_model_digests": identities, "verified": verified,
            "replay_sha256": hashlib.sha256(replay_path.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, choices=range(1, 7), default=4)
    args = parser.parse_args()
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != ARCHIVE:
        parser.error("Supply the release archive at commit 19eafab")
    out = args.output.resolve()
    if out.exists() and any(out.iterdir()):
        parser.error("Use an empty output directory")
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as directory:
        tmp = Path(directory)
        with ZipFile(args.archive) as dist:
            dist.extractall(tmp)
        app = tmp / "stand-off-demo"
        tuned = batch(app, out, GRID, TUNING, 256, args.workers)
        picks = {}
        for player, scales in GRID.items():
            picks[player] = select({s: tuned[player, s]["pooled"]["wins"] for s in scales})
        write(out / "tuning.json", {p: {s: tuned[p,s] for s in scales} for p, scales in GRID.items()})
        write(out / "selection.json", picks)
        selected_and_comparator = {p: [s, 35] for p, s in picks.items()}
        qualified = batch(app, out, selected_and_comparator, QUALIFY, 2048, args.workers)
        write(out / "qualification.json", {p: {s: qualified[p,s] for s in sorted(set(scales))}
                                            for p, scales in selected_and_comparator.items()})
        radius = math.sqrt(math.log(80) / (2 * 2048))
        summary = {}
        for p, s in picks.items():
            rate = qualified[p,s]["pooled"]["outright_win_rate"]
            lo, hi = max(0., rate-radius), min(1., rate+radius)
            status = "inside" if .21 <= lo and hi <= .29 else "disjoint" if hi < .21 or lo > .29 else "overlapping"
            summary[p] = {"selected_scale": s/100, "pooled": qualified[p,s]["pooled"], "simultaneous": [lo,hi],
                          "status": status, "comparator": qualified[p,35]["pooled"],
                          "rate_difference": rate-qualified[p,35]["pooled"]["outright_win_rate"]}
        write(out / "summary.json", {"archive_sha256": ARCHIVE,
              "protocol_sha256": hashlib.sha256((HERE / "protocol.rst").read_bytes()).hexdigest(),
              "players": summary, "both_inside": all(x["status"] == "inside" for x in summary.values())})
        write(out / "example.json", fixture(app, out, picks["veteran"], qualified["veteran", picks["veteran"]], tmp))


if __name__ == "__main__":
    main()
