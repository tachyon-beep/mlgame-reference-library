"""Export a one-entry checkpoint with scaled policy logits for the offline spectator."""

import argparse
import hashlib
import json
import math
import os
import stat
from pathlib import Path
from tempfile import NamedTemporaryFile

from engine import feature_names
from spectator_policies import descriptor, local_checkpoint


def _identical_output(path, payload):
    """Accept only a regular file with the exact bytes this command would publish."""
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return False
    if stat.S_ISREG(mode):
        with path.open("rb") as stream:
            if stream.read(len(payload) + 1) == payload:
                return True
    raise FileExistsError(f"Output exists and differs from the requested checkpoint: {path}")


def scale_checkpoint(input_path, output_path, *, scale, policy_key=None):
    """Scale a local checkpoint and atomically publish or verify the identical derived file.

    Returns the selected key, rules version, scale and hashes of both files and models.
    Linear packs use only the standard library. Gym packs use the spectator's NumPy adapter.
    """
    if type(scale) not in (int, float) or not 0 <= scale <= 1 or not math.isfinite(scale):
        raise ValueError("Scale must be a finite number between 0 and 1 inclusive")
    scale = float(scale)
    source, output = Path(input_path), Path(output_path)
    if output.exists() and source.samefile(output):
        raise ValueError("Input and output must be different files")

    # The public loader needs the rules revision before it validates the selected entry.
    # Match its file bound and confirm that both reads describe the same input bytes.
    limit = 2 * 1024 * 1024
    with source.open("rb") as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("Local checkpoint packs must fit within 2 MiB")
    try:
        doc = json.loads(raw)
    except (UnicodeError, RecursionError, json.JSONDecodeError) as exc:
        raise ValueError("Could not read the checkpoint JSON") from exc
    rules = doc.get("rules_version") if isinstance(doc, dict) else None
    names = list(feature_names(rules))
    model, info = local_checkpoint(source, policy_key, rules)
    original = info["checkpoint"]
    if original["file_sha256"] != hashlib.sha256(raw).hexdigest():
        raise ValueError("Input checkpoint changed during export")

    key = original["key"]
    base = descriptor(model)
    derived = {"format": 1, "rules_version": rules, "features": names}
    if base["type"] == "linear":
        method = "scale_linear_weights"
        expected = [w * scale for w in base["weights"]]
        derived["policies"] = {key: {"weights": expected}}
    else:
        method = "scale_gym_output_weights"
        matrix, bias, output_weights = base["parameters"]
        expected = [matrix, bias, [w * scale for w in output_weights]]
        derived.update({k: doc[k] for k in ("registered_environment", "input_features", "hidden_units")})
        derived["actors"] = {str(base["replica_seed"]): {base["stage"]: expected}}

    derived["derivation"] = {"method": method, "scale": scale, "source_key": key,
                             "source_file_sha256": original["file_sha256"], "source_model_sha256": original["model_sha256"]}
    payload = (json.dumps(derived, indent=2, allow_nan=False) + "\n").encode()

    def verify(path):
        loaded, checked = local_checkpoint(path, None, rules)
        selected = checked["checkpoint"]
        rebuilt = descriptor(loaded)
        if (selected["key"] != key or rebuilt["type"] != base["type"]
                or rebuilt.get("weights", rebuilt.get("parameters")) != expected
                or selected["file_sha256"] != hashlib.sha256(payload).hexdigest()):
            raise ValueError("Derived checkpoint did not reproduce the intended export")
        return selected

    if _identical_output(output, payload):
        selected = verify(output)
    else:
        # Validate before publication. The link cannot replace a concurrent writer.
        temporary = None
        try:
            with NamedTemporaryFile(mode="wb", dir=output.parent, prefix=".scaled-", delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            selected = verify(temporary)
            try:
                os.link(temporary, output)
            except FileExistsError:
                if not _identical_output(output, payload):
                    raise
                selected = verify(output)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    return {"key": key, "rules_version": rules, "scale": scale,
            "source_file_sha256": original["file_sha256"], "source_model_sha256": original["model_sha256"],
            "output_file_sha256": selected["file_sha256"], "output_model_sha256": selected["model_sha256"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", metavar="INPUT", type=Path)
    parser.add_argument("--policy-key", help="linear entry name or Gym replica:stage; optional for a single entry")
    parser.add_argument("--scale", required=True, type=float, help="logit multiplier from 0 to 1")
    parser.add_argument("--output", required=True, type=Path, help="destination for the derived checkpoint; identical reruns are accepted")
    args = parser.parse_args()
    try:
        info = scale_checkpoint(args.input, args.output, scale=args.scale, policy_key=args.policy_key)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(info, sort_keys=True))


if __name__ == "__main__":
    main()
