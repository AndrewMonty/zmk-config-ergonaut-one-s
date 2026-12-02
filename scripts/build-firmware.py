"""Build the GitHub Actions matrix in a persistent local west workspace."""

import hashlib
import os
from pathlib import Path
import shlex
import shutil
import subprocess

import yaml


def run(*args):
    print(f"+ {shlex.join(args)}", flush=True)
    subprocess.run(args, check=True)


def main():
    workspace = Path("/workspace")
    os.chdir(workspace)
    manifest = workspace / "config/west.yml"
    stamp = workspace / ".manifest-sha256"
    digest = hashlib.sha256(manifest.read_bytes()).hexdigest()

    if not (workspace / ".west").exists():
        run("west", "init", "-l", "config")

    if (
        os.environ.get("ZMK_UPDATE") == "1"
        or not stamp.exists()
        or stamp.read_text() != digest
    ):
        run("west", "update")
        stamp.write_text(digest)

    run("west", "zephyr-export")
    matrix = yaml.safe_load((workspace / "build.yaml").read_text())
    output = Path("/output")
    output.mkdir(parents=True, exist_ok=True)

    for target in matrix["include"]:
        board = target["board"]
        shield = target.get("shield")
        name = target.get("artifact-name") or (
            f"{shield}-{board}-zmk" if shield else f"{board}-zmk"
        )
        build_dir = workspace / "build" / name
        args = [
            "west", "build", "-p", "auto", "-s", "zmk/app",
            "-d", str(build_dir), "-b", board,
        ]
        if target.get("snippet"):
            args.extend(["-S", target["snippet"]])
        args.extend(["--", "-DZMK_CONFIG=/workspace/config"])
        if shield:
            args.append(f"-DSHIELD={shield}")
        args.extend(shlex.split(target.get("cmake-args", "")))
        run(*args)
        destination = output / f"{name}.uf2"
        shutil.copy2(build_dir / "zephyr/zmk.uf2", destination)
        print(f"Firmware: {destination}", flush=True)


if __name__ == "__main__":
    main()
