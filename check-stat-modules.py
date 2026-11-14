#!/usr/bin/env python3
"""Reassemble SCHET/MES86 privately and compare with BEMSH objects on 2113."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from bemsh_object import BemshObject, compare_objects


MODULES = {
    "schet": ("СЧЕТ", "01300", 5),
    "mes86": ("МЕС86", "01305", 3),
}
REPO = Path(__file__).resolve().parent


def run(command, cwd, env, log):
    with log.open("w") as output:
        subprocess.run(command, cwd=cwd, env=env, stdout=output,
                       stderr=subprocess.STDOUT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modules", nargs="*", choices=tuple(MODULES), metavar="MODULE")
    parser.add_argument("--besm6-path", default=os.environ.get("BESM6_PATH", "/usr/local/share/besm6"))
    parser.add_argument("--output-dir", type=Path,
                        help="new directory for logs, objects and private scratch disk")
    args = parser.parse_args()
    modules = args.modules or list(MODULES)
    volume_path = os.pathsep.join(str(Path(p).resolve()) for p in args.besm6_path.split(os.pathsep))
    if args.output_dir:
        work = args.output_dir.resolve()
        work.mkdir(parents=True, exist_ok=False)
    else:
        work = Path(tempfile.mkdtemp(prefix="re-dispak-stat-"))
    print(f"Results: {work}", flush=True)
    (work / "home").mkdir()
    (work / "src").mkdir()
    (work / "build").mkdir()
    for script in ("asm.pl", "prn.sh", "flatten.pl"):
        (work / script).symlink_to(REPO / script)
    env = dict(os.environ, HOME=str(work / "home"), BESM6_PATH=volume_path)
    scratch_env = dict(env, BESM6_PATH=str(work / "build/disk") + os.pathsep + volume_path)
    (work / "build/modloc.txt").write_text(
        "".join(f"{MODULES[name][0]} {1 + i * 8:04o} {MODULES[name][2]:02o}\n"
                for i, name in enumerate(modules)))
    report = []
    failed = False
    for i, name in enumerate(modules):
        module, zone, zones = MODULES[name]
        source = (REPO / "src" / f"{name}.be").read_bytes()
        (work / "src" / f"{name}.be").write_bytes(source)
        original_path = work / f"{name}-original.bin"
        rebuilt_path = work / f"{name}-rebuilt.bin"
        run(["besmtool", "dump", "2113", f"--start={zone}", f"--length={zones}",
             f"--to-file={original_path}"], work, env, work / f"{name}-extract.log")
        run(["./asm.pl", f"src/{name}.be"], work, env, work / f"{name}-assemble.log")
        listing = (work / "build/lst" / f"{name}.lst").read_text(encoding="utf-8-sig")
        counts = re.findall(r"^ЧИСЛО ОШИБОК=(\d+)\. МАКС СЕРЬЕЗН=(\d+)\.", listing, re.M)
        if counts != [("0000", "0")]:
            raise ValueError(f"{module}: assembly failed; see {work / 'build/lst' / (name + '.lst')}")
        run(["besmtool", "dump", "2222", f"--start={1 + i * 8:04o}", f"--length={zones}",
             f"--to-file={rebuilt_path}"], work, scratch_env, work / f"{name}-dump.log")
        for path in (original_path, rebuilt_path):
            if path.stat().st_size != zones * 6144:
                raise ValueError(f"{path}: incomplete zone dump")
        original, rebuilt = BemshObject(original_path), BemshObject(rebuilt_path)
        if original.name != module:
            raise ValueError(f"2113:{zone}: expected {module}, got {original.name}")
        differences = compare_objects(original, rebuilt)
        (work / f"{name}.diff").write_text("\n".join(differences) + ("\n" if differences else ""))
        status = "DIFF" if differences else "OK"
        failed |= bool(differences)
        print(f"{module}: {status}; {original.length} words, {len(original.entries)} entries, "
              f"{len(original.externs) - 1} externals", flush=True)
        report.append(dict(module=module, volume=2113, zone=zone, zones=zones,
                           source_sha256=hashlib.sha256(source).hexdigest(),
                           original_sha256=hashlib.sha256(original_path.read_bytes()).hexdigest(),
                           rebuilt_sha256=hashlib.sha256(rebuilt_path.read_bytes()).hexdigest(),
                           words=original.length, differences=len(differences)))
    (work / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"check-stat-modules: {error}", file=sys.stderr)
        sys.exit(1)
