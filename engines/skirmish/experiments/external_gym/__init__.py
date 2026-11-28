"""An independent learner using the public Gymnasium interface."""

import hashlib
import json


def parameter_digest(parameters):
    source = json.dumps(parameters, allow_nan=False, separators=(",", ":")).encode()
    return hashlib.sha256(source).hexdigest()
