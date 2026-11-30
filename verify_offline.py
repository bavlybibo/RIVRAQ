"""Independent command-line offline verifier for shared evidence capsules."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from rivraq.capsule import verify_capsule
from rivraq.science import EvidenceError


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify RIVRAQ capsule without network access")
    parser.add_argument("capsule", type=Path)
    parser.add_argument("--trusted-public-key", type=Path,
                        help="Out-of-band pinned Ed25519 PEM public key; do not trust a key from the capsule itself")
    args = parser.parse_args()
    try:
        evidence = args.capsule.read_bytes()
        anchor = args.trusted_public_key.read_bytes() if args.trusted_public_key else None
        result = verify_capsule(evidence, trusted_public_pem=anchor)
    except (EvidenceError, OSError) as exc:
        print(json.dumps({"integrity": "FAIL", "detail": str(exc)}))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
