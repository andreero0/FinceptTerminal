#!/usr/bin/env python3
"""Audit or stage Fincept's council update without installing or launching it.

The staged bundle starts as the installed app, preserving the repaired runtime.
Only the main executable and the two explicit script resources may be replaced.
No macdeployqt, framework rewriting, application registration or settings access.
"""
import argparse
import ast
import ctypes
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys

REPO = Path(__file__).resolve().parents[3]
EXECUTABLE = "Contents/MacOS/FinceptTerminal"
MAIN_RPATH = "@executable_path/../Frameworks"
SCRIPT_LINK = "Contents/Resources/scripts"
SCRIPT_UPDATES = ("fincept_mcp/edgar/base.py", "council_handoff.py")
REPAIRED_RUNTIME = {
    "Contents/Frameworks/QtGui.framework/Versions/A/QtGui": "c94ceeb295ab7257608d32c400c15653b651f41c0512e6a03cec1522eedba976",
    "Contents/PlugIns/platforms/libqcocoa.dylib": "636aafe671b9c5b0f90f69cb9265523fcecff4d5057dbd555dbf53e1cb89b980",
}
MACHO_MAGIC = {bytes.fromhex(x) for x in ("feedface", "cefaedfe", "feedfacf", "cffaedfe", "cafebabe", "bebafeca", "cafebabf", "bfbafeca")}
LOAD_COMMANDS = {"LC_LOAD_DYLIB", "LC_LOAD_WEAK_DYLIB", "LC_REEXPORT_DYLIB", "LC_LOAD_UPWARD_DYLIB"}


def run(*args):
    result = subprocess.run([str(x) for x in args], capture_output=True, text=True)
    if result.returncode:
        raise ValueError(f"{args[0]} failed: {result.stderr.strip() or result.stdout.strip()}")
    return result.stdout


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def is_system(path):
    return path.startswith("/usr/lib/") or path.startswith("/System/Library/")


def macho_files(app):
    for path in sorted(app.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        with path.open("rb") as handle:
            if handle.read(4) in MACHO_MAGIC:
                yield path


def load_commands(path):
    text = run("otool", "-l", path)
    deps, rpaths = [], []
    for block in re.split(r"\bLoad command \d+\n", text)[1:]:
        command = re.search(r"^\s*cmd (LC_\S+)\s*$", block, re.MULTILINE)
        if not command:
            continue
        kind = command.group(1)
        if kind in LOAD_COMMANDS:
            match = re.search(r"^\s*name (.*?) \(offset \d+\)\s*$", block, re.MULTILINE)
            require(match is not None, f"Unparsed dependency in {path}")
            deps.append(match.group(1))
        elif kind == "LC_RPATH":
            match = re.search(r"^\s*path (.*?) \(offset \d+\)\s*$", block, re.MULTILINE)
            require(match is not None, f"Unparsed rpath in {path}")
            rpaths.append(match.group(1))
    # Universal libraries repeat load commands per architecture.
    return {"dependencies": list(dict.fromkeys(deps)), "rpaths": list(dict.fromkeys(rpaths))}


def expanded_path(value, image, executable):
    for prefix, base in (("@loader_path", image.parent), ("@executable_path", executable.parent)):
        if value == prefix or value.startswith(prefix + "/"):
            return (base / value[len(prefix):].lstrip("/")).resolve()
    if value.startswith("/"):
        return Path(value).resolve()
    return None


def audit_dependencies(app):
    executable = app / EXECUTABLE
    main = load_commands(executable)
    require(main["rpaths"] == [MAIN_RPATH], "Main executable must use only the bundled Frameworks rpath")
    images = []
    for image in macho_files(app):
        commands = load_commands(image)
        image_rpaths = []
        for rpath in commands["rpaths"]:
            resolved = expanded_path(rpath, image, executable)
            require(resolved is not None and (resolved.is_relative_to(app) or is_system(str(resolved))),
                    f"External or unsupported rpath in {image.relative_to(app)}: {rpath}")
            image_rpaths.append(resolved)
        inherited = [expanded_path(p, executable, executable) for p in main["rpaths"]]
        checked = []
        for dependency in commands["dependencies"]:
            if is_system(dependency):
                checked.append({"dependency": dependency, "resolution": "macOS system/dyld shared cache"})
                continue
            if dependency.startswith("@rpath/"):
                suffix = dependency[len("@rpath/"):]
                candidates = [(p / suffix).resolve() for p in image_rpaths + inherited if p is not None]
            else:
                resolved = expanded_path(dependency, image, executable)
                candidates = [resolved] if resolved is not None else []
            found = next((p for p in candidates if p.is_file() and p.is_relative_to(app)), None)
            require(found is not None, f"Unresolved or external dependency in {image.relative_to(app)}: {dependency}")
            checked.append({"dependency": dependency, "resolution": str(found.relative_to(app))})
        images.append({"path": str(image.relative_to(app)), "sha256": digest(image),
                       "rpaths": commands["rpaths"], "dependencies": checked})
    require(bool(images), "No Mach-O files were found")
    return images


_xattr_libc = None


def extended_attribute_hashes(path):
    """Hash every attribute; macOS Python may omit os.listxattr/getxattr."""
    if hasattr(os, "listxattr") and hasattr(os, "getxattr"):
        return {name: hashlib.sha256(os.getxattr(path, name)).hexdigest()
                for name in sorted(os.listxattr(path))}
    require(sys.platform == "darwin", "No supported extended-attribute reader on this platform")
    global _xattr_libc
    if _xattr_libc is None:
        _xattr_libc = ctypes.CDLL(None, use_errno=True)
        _xattr_libc.listxattr.argtypes = [ctypes.c_char_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int]
        _xattr_libc.listxattr.restype = ctypes.c_ssize_t
        _xattr_libc.getxattr.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_void_p,
                                        ctypes.c_size_t, ctypes.c_uint32, ctypes.c_int]
        _xattr_libc.getxattr.restype = ctypes.c_ssize_t
    encoded = os.fsencode(path)

    def checked(result):
        if result < 0:
            number = ctypes.get_errno()
            raise OSError(number, os.strerror(number), str(path))
        return result

    size = checked(_xattr_libc.listxattr(encoded, None, 0, 0))
    if not size:
        return {}
    names_buffer = ctypes.create_string_buffer(size)
    count = checked(_xattr_libc.listxattr(encoded, names_buffer, size, 0))
    result = {}
    for name in sorted(names_buffer.raw[:count].split(b"\0")):
        if not name:
            continue
        size = checked(_xattr_libc.getxattr(encoded, name, None, 0, 0, 0))
        value_buffer = ctypes.create_string_buffer(max(1, size))
        count = checked(_xattr_libc.getxattr(encoded, name, value_buffer, size, 0, 0))
        require(count == size, "Extended attribute changed while reading: " + str(path))
        result[os.fsdecode(name)] = hashlib.sha256(value_buffer.raw[:count]).hexdigest()
    return result


def snapshot_tree(app):
    snapshot = {}
    for path in sorted(app.rglob("*")):
        relative = str(path.relative_to(app))
        if path.is_symlink():
            snapshot[relative] = {"kind": "symlink", "target": os.readlink(path)}
        elif path.is_file():
            snapshot[relative] = {"kind": "file", "sha256": digest(path),
                                  "mode": stat.S_IMODE(path.stat().st_mode), "bytes": path.stat().st_size,
                                  "xattrs": extended_attribute_hashes(path)}
    return snapshot


def audit_app(app):
    app = Path(app).resolve(strict=True)
    require(app.is_dir() and app.suffix == ".app", "Expected an existing .app directory")
    for relative, expected in REPAIRED_RUNTIME.items():
        require(digest(app / relative) == expected, "Repaired runtime hash differs: " + relative)
    link = app / SCRIPT_LINK
    require(link.is_symlink() and os.readlink(link) == "../MacOS/scripts", "Resources/scripts symlink changed")
    for path in app.rglob("*"):
        if path.is_symlink():
            require(path.resolve().is_relative_to(app) and path.exists(), "Escaping or broken bundle symlink: " + str(path))
    images = audit_dependencies(app)
    run("codesign", "--verify", "--deep", "--strict", app)
    return {"app": str(app), "executable_sha256": digest(app / EXECUTABLE),
            "repaired_runtime": REPAIRED_RUNTIME, "scripts_symlink": os.readlink(link),
            "mach_o_files_checked": len(images), "mach_o": images, "dependency_problems": [],
            "signature": "deep strict verification passed"}


def patch_executable(path, app):
    commands = load_commands(path)
    changes = []
    for dependency in commands["dependencies"]:
        if dependency.startswith("/opt/homebrew/") or dependency.startswith("/usr/local/"):
            name = Path(dependency).name
            require(name in ("libssl.3.dylib", "libcrypto.3.dylib"), "Unexpected external build dependency: " + dependency)
            require((app / "Contents/Frameworks" / name).is_file(), "Bundled OpenSSL library is missing: " + name)
            replacement = "@rpath/" + name
            run("install_name_tool", "-change", dependency, replacement, path)
            changes.append({"dependency": dependency, "replacement": replacement})
    for rpath in commands["rpaths"]:
        if rpath != MAIN_RPATH:
            run("install_name_tool", "-delete_rpath", rpath, path)
            changes.append({"removed_rpath": rpath})
    if MAIN_RPATH not in commands["rpaths"]:
        run("install_name_tool", "-add_rpath", MAIN_RPATH, path)
        changes.append({"added_rpath": MAIN_RPATH})
    return changes


def stage_app(base_app, built_executable, source_scripts, stage_root):
    base_app = Path(base_app).resolve(strict=True)
    built_executable = Path(built_executable).resolve(strict=True)
    source_scripts = Path(source_scripts).resolve(strict=True)
    stage_root = Path(stage_root).absolute()
    build_root = (REPO / "fincept-qt/build").resolve()
    require(stage_root.resolve().is_relative_to(build_root) and stage_root.resolve() != build_root,
            "Stage root must be its own directory inside this worktree's fincept-qt/build")
    require(not stage_root.is_symlink() and stage_root.parent.resolve().is_relative_to(build_root), "Unsafe stage root")
    stage = stage_root / "FinceptTerminal.app"
    require(not stage.exists() and not stage.is_symlink(), "Staged app already exists; choose a fresh stage root")
    require(not base_app.is_relative_to(stage_root.resolve()), "Base app cannot be inside the new stage")
    run("git", "-C", REPO, "check-ignore", "--quiet", str(stage_root.relative_to(REPO)))
    inputs = {"executable": {"path": str(built_executable), "sha256": digest(built_executable)}}
    for relative in SCRIPT_UPDATES:
        source = source_scripts / relative
        require(source.is_file() and not source.is_symlink(), "Missing regular replacement script: " + str(source))
        ast.parse(source.read_text(), filename=str(source))
        inputs[relative] = {"path": str(source), "sha256": digest(source)}
    baseline_audit = audit_app(base_app)
    baseline = snapshot_tree(base_app)
    stage_root.mkdir(parents=True, exist_ok=True)
    run("ditto", base_app, stage)
    require(snapshot_tree(stage) == baseline, "Initial staged copy does not match the installed bundle")
    shutil.copy2(built_executable, stage / EXECUTABLE)
    for relative in SCRIPT_UPDATES:
        target = stage / "Contents/MacOS/scripts" / relative
        require(target.parent.resolve().is_relative_to(stage), "Replacement script escaped the staged app")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_scripts / relative, target)
        require(digest(target) == inputs[relative]["sha256"], "Source script changed while staging: " + relative)
    require(digest(stage / EXECUTABLE) == inputs["executable"]["sha256"], "Built executable changed while copying")
    patches = patch_executable(stage / EXECUTABLE, stage)
    # Scripts inside MacOS are nested code: sign only the explicit updates
    # before sealing the outer app. --force --deep would also rewrite preserved
    # runtime signatures, changing the two repaired binaries that must stay exact.
    for relative in SCRIPT_UPDATES:
        target = stage / "Contents/MacOS/scripts" / relative
        run("codesign", "--force", "--sign", "-", target)
        require(digest(target) == inputs[relative]["sha256"], "Signing changed script bytes: " + relative)
    run("codesign", "--force", "--sign", "-", stage)
    audit = audit_app(stage)
    current = snapshot_tree(stage)
    changed = {name for name in set(baseline) | set(current) if baseline.get(name) != current.get(name)}
    allowed = {EXECUTABLE, "Contents/_CodeSignature/CodeResources"}
    allowed.update("Contents/MacOS/scripts/" + s for s in SCRIPT_UPDATES)
    require(changed <= allowed, "Unexpected bundle changes: " + ", ".join(sorted(changed - allowed)))
    require(snapshot_tree(base_app) == baseline, "Installed base changed during staging; inspect before using this artifact")
    for source in inputs.values():
        require(digest(source["path"]) == source["sha256"], "An input changed during staging: " + source["path"])
    result = {"status": "staged_not_installed_or_launched", "created_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "base_app": str(base_app), "base_executable_sha256": baseline_audit["executable_sha256"],
              "source_inputs": inputs, "executable_link_patches": patches,
              "changed_files": {name: {"before": baseline.get(name), "after": current.get(name)} for name in sorted(changed)},
              "installed_app_unchanged": True, **audit}
    report = stage_root / "stage-validation.json"
    with report.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    return result, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    audit = sub.add_parser("audit", help="Read-only dependency, repaired-runtime and deep signature audit")
    audit.add_argument("--app", type=Path, required=True)
    audit.add_argument("--report", type=Path, help="Optional new JSON audit file; refuses overwrite")
    stage = sub.add_parser("stage", help="Create a new ignored build-stage app; never install or launch it")
    stage.add_argument("--base-app", type=Path, required=True, help="Verified installed app with repaired Qt runtime")
    stage.add_argument("--built-executable", type=Path, required=True)
    stage.add_argument("--source-scripts", type=Path, required=True, help="Scripts root containing fincept_mcp/edgar/base.py and council_handoff.py")
    stage.add_argument("--stage-root", type=Path, required=True, help="Fresh subfolder of this worktree's ignored fincept-qt/build")
    args = parser.parse_args()
    try:
        if args.command == "audit":
            result = audit_app(args.app)
            report = args.report
            if report:
                report.parent.mkdir(parents=True, exist_ok=True)
                with report.open("x", encoding="utf-8") as handle:
                    json.dump(result, handle, indent=2)
                    handle.write("\n")
        else:
            result, report = stage_app(args.base_app, args.built_executable, args.source_scripts, args.stage_root)
        print(json.dumps({"status": result.get("status", "audit_passed"), "app": result["app"],
                          "executable_sha256": result["executable_sha256"], "mach_o_files_checked": result["mach_o_files_checked"],
                          "signature": result["signature"], "report": str(report.absolute()) if report else None}))
    except (ValueError, OSError) as exc:
        parser.exit(2, "STAGING REFUSED: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
