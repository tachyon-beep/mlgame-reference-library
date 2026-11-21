"""Run a viewer check on a temporary loopback server containing the current build.

Usage: python3 scripts/browser_check.py web/tests/replay.cjs /path/to/complete-replay.json
Use -- before the check path after a final --add-opponent NAME PATH [KEY] option.
Playwright is required only for browser checks. Optional environment variables
PLAYWRIGHT_MODULE and CHROMIUM_PATH select an existing installation.
"""
import argparse
import subprocess
import sys
from pathlib import Path
from threading import Thread

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from demo import Handler, LINEUPS, LIVE_RULES_VERSION, Server


class QuietRequests(Handler):
    def log_request(self, code="-", size="-"):
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rules-version", type=int, default=LIVE_RULES_VERSION)
    parser.add_argument("--lineup", choices=LINEUPS, default="tiers")
    parser.add_argument("--checkpoint", type=Path)
    parser.add_argument("--policy-key")
    parser.add_argument("--add-opponent", dest="add_opponents", action="append", nargs="+", default=[],
                        metavar="ARG", help="NAME PATH [KEY] adds a named local checkpoint; repeat for more")
    parser.add_argument("--reference-checkpoint", type=Path)
    parser.add_argument("--reference-key")
    parser.add_argument("--quiet-http", action="store_true", help="Suppress per-request access lines during long runs")
    parser.add_argument("check", type=Path)
    parser.add_argument("arguments", nargs="*")
    args = parser.parse_args()
    with Server(("127.0.0.1", 0), rules_version=args.rules_version, lineup=args.lineup,
                checkpoint=args.checkpoint, policy_key=args.policy_key,
                reference_checkpoint=args.reference_checkpoint, reference_key=args.reference_key,
                add_opponents=args.add_opponents) as server:
        if args.quiet_http:
            server.RequestHandlerClass = QuietRequests
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}"
            completed = subprocess.run(["node", str(args.check), url, *args.arguments])
        finally:
            server.shutdown()
            thread.join()
    return completed.returncode


if __name__ == "__main__":
    sys.exit(main())
