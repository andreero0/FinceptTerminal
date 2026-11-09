#!/usr/bin/env python3
"""Verify or apply the pinned, coordinated macOS accessibility backport.

No download, build, install, account access, or changes to the installed Qt kit.
The only writable target is the explicitly supplied, extracted Qt source tree.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_ownership(source):
    cocoa = (source / "src/plugins/platforms/cocoa/qcocoaaccessibilityelement.mm").read_text()
    cache = (source / "src/gui/accessible/qaccessiblecache_mac.mm").read_text()
    test = (source / "tests/auto/other/qaccessibilitymac/tst_qaccessibilitymac.mm").read_text()
    checks = {
        "QtGui retains cached native elements": "[element retain]" in cache,
        "QtGui releases removed native elements": "[element release]" in cache,
        "cache insertion reports ownership": "bool QAccessibleCache::insertElement" in cache,
        "Cocoa balances its allocation": "if (cache->insertElement(anId, element))" in cocoa,
        "Cocoa invalidation does not release itself": "[self release]" not in cocoa,
        "Cocoa teardown does not delete view-owned interfaces": "deleteInterface(" not in cocoa,
        "native selection regression body is included":
            "void tst_QAccessibilityMac::tableViewSelectionAfterModelChange()" in test,
    }
    failures = [name for name, passed in checks.items() if not passed]
    if failures:
        raise ValueError("Ownership verification failed: " + "; ".join(failures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path, help="Extracted qtbase-6.8.3 directory from the pinned GitHub v6.8.3 tag archive")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="Stage and check patches without modifying Qt source")
    mode.add_argument("--apply", action="store_true", help="Verify then apply both fixes to the supplied source tree")
    mode.add_argument("--verify", action="store_true", help="Require the source tree to contain the exact final backport")
    args = parser.parse_args()
    patch_dir = Path(__file__).resolve().parent
    source = args.source.resolve(strict=True)
    if not source.is_dir():
        raise ValueError("--source must be an existing extracted Qt source directory")
    manifest = json.loads((patch_dir / "series.json").read_text())
    files = manifest["source_files"]
    for entry in manifest["patches"]:
        if digest(patch_dir / entry["file"]) != entry["sha256"]:
            raise ValueError("Tracked upstream patch hash mismatch: " + entry["file"])
    actual = {}
    for relative in files:
        path = source / relative
        if path.is_symlink() or path.resolve(strict=True) != path or not path.is_file():
            raise ValueError("Source file is missing, not regular, or uses a symbolic link: " + relative)
        actual[relative] = digest(path)
    if all(actual[f] == files[f]["after_sha256"] for f in files):
        verify_ownership(source)
        print("Verified: both ownership fixes and the native regression test are already applied.")
        return
    if args.verify:
        raise ValueError("The source does not contain the exact final backport; run --check then --apply")
    if not all(actual[f] == files[f]["before_sha256"] for f in files):
        raise ValueError("Source differs from pristine Qt 6.8.3 or is partially patched. Use a fresh verified extraction; no files were changed.")
    with tempfile.TemporaryDirectory(prefix="a11y-patch-stage-", dir=source.parent) as tmp:
        staged = Path(tmp)
        for relative in files:
            (staged / relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source / relative, staged / relative)
        for entry in manifest["patches"]:
            result = subprocess.run(
                ["/usr/bin/patch", "-p1", "--batch", "--forward", "--fuzz=0", "--input", str(patch_dir / entry["file"])],
                cwd=staged, capture_output=True, text=True, check=False)
            log = result.stdout + result.stderr
            if result.returncode or any(word in log.lower() for word in ("ignoring", "failed", "reject")):
                raise ValueError("Patch did not apply completely; source unchanged.\n" + log)
        if not all(digest(staged / f) == files[f]["after_sha256"] for f in files):
            raise ValueError("Staged files differ from the verified backport; source unchanged")
        verify_ownership(staged)
        if args.check:
            print("Verified: both fixes apply with zero fuzz and produce the pinned source hashes; source unchanged.")
            return
        # The entire series has passed before the first target file is touched.
        for relative in files:
            target = source / relative
            descriptor, temporary = tempfile.mkstemp(prefix=".a11y-", dir=target.parent)
            os.close(descriptor)
            try:
                shutil.copy2(staged / relative, temporary)
                os.replace(temporary, target)
            finally:
                if os.path.exists(temporary):
                    os.unlink(temporary)
    verify_ownership(source)
    if not all(digest(source / f) == files[f]["after_sha256"] for f in files):
        raise ValueError("Final source hash verification failed")
    print("Applied and verified both ownership fixes. Build matched QtGui and Cocoa components; no runtime was installed.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        print("Qt accessibility backport refused: " + str(exc), file=sys.stderr)
        raise SystemExit(1)
