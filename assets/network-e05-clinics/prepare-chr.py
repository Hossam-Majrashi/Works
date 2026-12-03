#!/usr/bin/env python3
"""Download a pinned official MikroTik CHR image, without sudo or overwrites.
Usage: python3 prepare-image.py [--images-dir ~/GNS3/images/QEMU] [--archive ZIP]
The public project ZIP does not redistribute the proprietary RouterOS disk.
"""
import argparse
import hashlib
from pathlib import Path
import tempfile
import urllib.request
import zipfile

VERSION = '7.20.4'
ARCHIVE_SHA256 = '336946180bc979e04118e718c157b6cfc214a7f0ed5d9e4a6a9f3ac64b9c417c'
URL = f'https://download.mikrotik.com/routeros/{VERSION}/chr-{VERSION}.img.zip'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--images-dir', type=Path, default=Path.home()/'GNS3/images/QEMU')
    parser.add_argument('--archive', type=Path, help='Use an already downloaded official ZIP')
    args=parser.parse_args()
    destination=args.images_dir.expanduser()/f'chr-{VERSION}.img'
    if destination.exists():
        print(f'Already exists, not overwritten: {destination}')
        return
    print('MikroTik CHR is proprietary. Review the vendor license before use:')
    print('https://help.mikrotik.com/docs/spaces/ROS/pages/18350234/Cloud+Hosted+Router+CHR')
    print('Free tier: 1 Mbps upload/interface. Functional lab, not production benchmarking.')
    with tempfile.TemporaryDirectory(prefix='network-chr-') as temp:
        archive=args.archive or Path(temp)/'chr.zip'
        if not args.archive:
            print(f'Downloading {URL}')
            with urllib.request.urlopen(URL, timeout=90) as response, archive.open('wb') as out:
                while chunk := response.read(1024*1024):out.write(chunk)
        digest=hashlib.file_digest(archive.open('rb'),'sha256').hexdigest()
        if digest != ARCHIVE_SHA256:
            raise SystemExit('Archive hash mismatch; image NOT installed. Recheck the official source.')
        args.images_dir.expanduser().mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(archive) as z:
            expected=f'chr-{VERSION}.img'
            if expected not in z.namelist():raise SystemExit('Expected CHR disk missing')
            with z.open(expected) as src, destination.open('xb') as out:
                while chunk := src.read(1024*1024):out.write(chunk)
        print(f'Installed: {destination}')
        print('Open a .gns3 file, start CHR and apply the per-device configs from its README.')

if __name__=='__main__':main()
