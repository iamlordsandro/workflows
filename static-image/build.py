#!/usr/bin/env python3
"""Build a static OCI image from a consumer's packaged site."""
import argparse
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tarfile
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def extract_site(archive, target):
    with tarfile.open(archive, "r:gz") as source:
        for member in source:
            path = PurePosixPath(member.name)
            if path.is_absolute() or ".." in path.parts or not (member.isdir() or member.isfile()):
                raise ValueError(f"Expected a relative site file or directory: {member.name!r}")
            output = target / path
            if member.isdir():
                output.mkdir(exist_ok=True, parents=True)
            else:
                output.parent.mkdir(exist_ok=True, parents=True)
                with source.extractfile(member) as content, output.open("xb") as file:
                    shutil.copyfileobj(content, file)
                output.chmod(0o644)
    if not (target / "index.html").is_file():
        raise ValueError("The site archive must contain index.html at its root.")
    for directory in [target, *(entry for entry in target.rglob("*") if entry.is_dir())]:
        directory.chmod(0o755)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--image", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--application-source", type=Path,
                        help="Build the consumer's root Dockerfile with the tested site as a named context.")
    parser.add_argument("--platform", choices=["linux/arm64", "linux/amd64"], default="linux/arm64")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-f0-9]{40}", args.revision):
        parser.error("--revision requires the full Git commit SHA.")
    with TemporaryDirectory(prefix="product-image-") as directory:
        context = Path(directory)
        site = context / "site"
        site.mkdir()
        extract_site(args.archive, site)
        build = ["docker", "build", "--platform", args.platform]
        if args.application_source:
            root = args.application_source.resolve(strict=True)
            build.extend(["--build-context", f"site={site}", "--file", str(root / "Dockerfile")])
        else:
            root = context
            shutil.copyfile(ROOT / "site.conf", context / "site.conf")
            build.extend(["--file", str(ROOT / "Dockerfile")])
        subprocess.run([*build,
            "--label", f"org.opencontainers.image.revision={args.revision}",
            "--label", f"org.opencontainers.image.source={args.source}",
            "--tag", args.image, str(root),
        ], check=True)


if __name__ == "__main__":
    main()
