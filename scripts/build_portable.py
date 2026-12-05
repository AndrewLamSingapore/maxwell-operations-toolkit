"""Build a deterministic Python-only Maxwell teaching application.

Includes only explicitly reviewed package files, no private policy, customer
data, caches, dependencies or Git history. Python 3.10+ is required to run it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "maxwell_toolkit/__init__.py",
    "maxwell_toolkit/__main__.py",
    "maxwell_toolkit/cli.py",
    "maxwell_toolkit/demo_policy.json",
    "maxwell_toolkit/estimator.py",
)
ENTRY = b"from maxwell_toolkit.cli import main\nraise SystemExit(main())\n"


def build(output: Path) -> dict:
    payloads = {}
    for name in FILES:
        source = ROOT / name
        if source.is_symlink() or not source.is_file():
            raise ValueError("Expected reviewed ordinary file: " + name)
        payloads[name] = source.read_bytes()
    if payloads["maxwell_toolkit/demo_policy.json"] != (ROOT / "config/demo_policy.json").read_bytes():
        raise ValueError("Packaged policy differs from reviewed teaching policy")
    payloads["__main__.py"] = ENTRY
    output.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation; never replace an earlier recovery package.
    with output.open("xb") as stream:
        try:
            with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                for name, data in sorted(payloads.items()):
                    entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                    entry.create_system = 3
                    entry.external_attr = 0o100644 << 16
                    entry.compress_type = zipfile.ZIP_DEFLATED
                    archive.writestr(entry, data, compresslevel=9)
        except Exception:
            stream.close()
            output.unlink(missing_ok=True)
            raise
    return {"schema": 1, "file": output.name, "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
            "runtime": "Python 3.10+ standard library only", "files": sorted(payloads),
            "scope": "illustrative estimator; no actual rates, commercial quotation or production data"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    print(json.dumps(build(parser.parse_args().output), indent=2))


if __name__ == "__main__":
    main()
