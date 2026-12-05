#!/usr/bin/env python3
"""Make a new PRIVATE GNS3 working copy for a migrated Packet Tracer lab. Never overwrite disks or publish passwords."""
import argparse
import json
import os
from pathlib import Path
import secrets
import shutil


def prepare(source, destination, images):
    source = source.resolve()
    destination = destination.expanduser().resolve()
    images = images.expanduser().resolve()
    if destination == source or destination.is_relative_to(source) or 'assets' in destination.parts:
        raise SystemExit('Refusing a private workspace inside public assets/source.')
    if destination.exists():
        raise SystemExit('Destination already exists; refusing to overwrite projects or configured disks: ' + str(destination))
    image = images / 'chr-7.20.4.img'
    if not image.is_file():
        raise SystemExit('Missing CHR image: ' + str(image) + '; run prepare-image.py first.')
    project = json.loads((source / 'project.json').read_text())
    if project.get('labType') != 'pt-gns3':
        raise SystemExit('Not a Packet Tracer -> GNS3 migrated source.')
    old = os.umask(0o077)
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(source, destination)
        destination.chmod(0o700)
        (destination / '.lab-password').write_text(secrets.token_urlsafe(24) + '\n')
        (destination / '.lab-password').chmod(0o600)
        (destination / '.prepared-source').write_text(project['sourceSha256'] + '\n')
        (destination / 'PRIVATE-START-HERE.txt').write_text(
            f"Open {project['id']}.gns3 in GNS3. Devices do not auto-start.\n"
            "This is a NEW, initially unconfigured copy, not preaccepted networking.\n"
            "The local admin password is in .lab-password (0600); define LabPassword before applying each RSC once.\n"
            "A .configured marker in a separately tested working copy means configs were applied to that source only; do not apply twice.\n"
            "Keep the entire workspace, differential disks and original CHR backing image; do not publish them.\n"
        )
        print('Private project:', destination / (project['id'] + '.gns3'))
        print('Private password generated in .lab-password (0600); never publish it. Apply CHR files once through Console.')
    finally:
        os.umask(old)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--images', type=Path, default=Path.home() / 'GNS3/images/QEMU')
    args = parser.parse_args()
    prepare(Path(__file__).resolve().parent, args.destination, args.images)


if __name__ == '__main__':
    main()
