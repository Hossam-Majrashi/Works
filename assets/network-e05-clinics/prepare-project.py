#!/usr/bin/env python3
"""Prepare PRIVATE working copies; never put disks, passwords or seed ISOs on the website.
Standard library only. Requires qemu-img, qemu-system-x86_64, openssl and xorriso/genisoimage.
"""
import argparse
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shlex
import shutil
import subprocess
import tempfile
import urllib.request
import uuid

IMAGE = 'enterprise-ubuntu24-business-v2.qcow2'
BASE_URL = 'https://cloud-images.ubuntu.com/noble/current/'
DOWNLOAD = 'noble-server-cloudimg-amd64.img'
PACKAGES = ['nginx','dnsmasq','chrony','samba','smbclient','rsyslog','prometheus','prometheus-node-exporter','asterisk','sip-tester','nftables','curl','dnsutils','tcpdump','netcat-openbsd','openssl','python3','cups-daemon','cups-client','cups-ipp-utils']

def run(args, **kw):
    return subprocess.run([str(a) for a in args], check=True, **kw)

def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n')
    path.chmod(0o600)

def iso(destination, user, meta, network=None):
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        (root/'user-data').write_text('#cloud-config\n'+json.dumps(user))
        (root/'meta-data').write_text(json.dumps(meta))
        if network is not None:(root/'network-config').write_text(json.dumps(network))
        tool=shutil.which('genisoimage') or shutil.which('xorriso')
        if not tool:raise SystemExit('Install genisoimage or xorriso first.')
        command=[tool]+(['-as','mkisofs'] if Path(tool).name=='xorriso' else [])
        run(command+['-quiet','-output',destination,'-volid','cidata','-joliet','-rock',root])
        destination.chmod(0o600)

def ensure_base(images):
    output=images/IMAGE
    if output.exists():
        if not (images/(IMAGE+'.build.json')).exists():raise SystemExit('Existing image has no build record. Refusing to assume it is prepared.')
        print('Using previously prepared base:',output)
        return
    for tool in ('qemu-img','qemu-system-x86_64','openssl'):
        if not shutil.which(tool):raise SystemExit('Missing tool: '+tool)
    images.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='enterprise-base-',dir=images) as tmp:
        folder=Path(tmp); original=folder/DOWNLOAD
        print('Downloading official Ubuntu 24.04 cloud image; checking SHA256SUMS over HTTPS.',flush=True)
        sums=urllib.request.urlopen(BASE_URL+'SHA256SUMS',timeout=60).read().decode()
        expected=next((line.split()[0] for line in sums.splitlines() if line.split()[-1].lstrip('*')==DOWNLOAD),None)
        if not expected:raise SystemExit('Official checksum missing for '+DOWNLOAD)
        with urllib.request.urlopen(BASE_URL+DOWNLOAD,timeout=120) as src, original.open('wb') as dest:shutil.copyfileobj(src,dest)
        if hashlib.file_digest(original.open('rb'),'sha256').hexdigest()!=expected:raise SystemExit('Checksum mismatch; image changed during download. Retry, do not bypass.')
        disk=folder/IMAGE
        run(['qemu-img','convert','-f','qcow2','-O','qcow2',original,disk])
        run(['qemu-img','resize',disk,'12G'])
        script='''#!/bin/bash
set -euxo pipefail
export DEBIAN_FRONTEND=noninteractive
printf '#!/bin/sh\\nexit 101\\n' > /usr/sbin/policy-rc.d
chmod 755 /usr/sbin/policy-rc.d
apt-get update
apt-get install -y '''+' '.join(PACKAGES)+'''
rm -f /usr/sbin/policy-rc.d
systemctl disable --now nginx dnsmasq chrony smbd nmbd prometheus prometheus-node-exporter asterisk || true
apt-get clean
dpkg-query -W > /var/lib/cv-base-packages.txt
truncate -s 0 /etc/machine-id
rm -f /var/lib/dbus/machine-id
ln -s /etc/machine-id /var/lib/dbus/machine-id
echo CV_BASE_READY > /dev/ttyS0
sync
systemctl poweroff
'''
        user={'hostname':'enterprise-base','ssh_pwauth':False,'disable_root':True,'users':[],
              'write_files':[{'path':'/root/prepare-cv-base.sh','permissions':'0700','content':script}],
              'runcmd':[['bash','/root/prepare-cv-base.sh']]}
        seed=folder/'base-seed.iso';iso(seed,user,{'instance-id':'enterprise-base-'+str(uuid.uuid4())})
        accelerator=['-enable-kvm'] if os.access('/dev/kvm',os.R_OK|os.W_OK) else []
        print('Installing base packages in an isolated QEMU user-network VM (not bridged to a physical LAN).',flush=True)
        log=images/(IMAGE+'.build.log')
        command=['qemu-system-x86_64',*accelerator,'-m','2048','-smp','2','-display','none','-monitor','none','-serial','stdio','-no-reboot',
                 '-drive',f'file={disk},if=virtio,format=qcow2','-drive',f'file={seed},media=cdrom,readonly=on',
                 '-netdev','user,id=net0','-device','virtio-net-pci,netdev=net0']
        with log.open('w') as stream:
            try:run(command,stdout=stream,stderr=subprocess.STDOUT,timeout=2700)
            except (subprocess.CalledProcessError,subprocess.TimeoutExpired):raise SystemExit('Base build failed. Read private log: '+str(log))
        if not re.search(r'^CV_BASE_READY\r?$',log.read_text(errors='replace'),re.MULTILINE):raise SystemExit('QEMU stopped without successful package preparation. Read '+str(log))
        run(['qemu-img','check',disk])
        shutil.move(disk,output);output.chmod(0o600)
        dump(images/(IMAGE+'.build.json'),{'upstream':BASE_URL+DOWNLOAD,'upstreamSha256':expected,'packages':PACKAGES,'imageSha256':hashlib.file_digest(output.open('rb'),'sha256').hexdigest(),
              'scope':'Base-image preparation only. No network-project acceptance tests have run. Package versions are recorded inside the image in /var/lib/cv-base-packages.txt.'})
        print('Base prepared:',output,flush=True)

def prepare(source, destination, images):
    source=source.resolve();destination=destination.expanduser().resolve()
    if destination==source or destination.is_relative_to(source) or 'assets' in destination.parts:
        raise SystemExit('Refusing to write private seed disks inside public assets/source. Choose a private GNS3 workspace.')
    if destination.exists():raise SystemExit('Destination already exists; keeping existing projects and disks untouched: '+str(destination))
    if not (images/IMAGE).exists():raise SystemExit('First run: python3 prepare-project.py --base-only')
    if not (images/'chr-7.20.4.img').exists():raise SystemExit('Missing official chr-7.20.4.img in '+str(images)+'; use prepare-chr.py first.')
    spec=json.loads((source/'project-spec.json').read_text())
    password=getpass.getpass('Private lab password [Enter generates one; 16+ letters/digits/_/-]: ')
    if not password:password=secrets.token_urlsafe(24)
    if not re.fullmatch(r'[A-Za-z0-9_-]{16,128}',password):raise SystemExit('Use 16–128 letters, digits, underscore or hyphen; no shared sample password.')
    hashed=run(['openssl','passwd','-6','-stdin'],input=password+'\n',capture_output=True,text=True).stdout.strip()
    old_umask=os.umask(0o077)
    try:
        destination.parent.mkdir(parents=True,exist_ok=True)
        shutil.copytree(source,destination)
        destination.chmod(0o700)
        (destination/'.lab-password').write_text(password+'\n');(destination/'.lab-password').chmod(0o600)
        seeds=destination/'project-files'/'seed-disks';seeds.mkdir(parents=True)
        for device in spec['linux']:
            name=device['name'];meta={'instance-id':str(uuid.uuid4()),'local-hostname':name.lower()}
            # Exact MAC match lets cloud-init rename ens3/ens4 BEFORE networkd waits.
            network={'version':2,'ethernets':{'lan':{'match':{'macaddress':device['mac']},'set-name':'eth0','dhcp4':False,
                     'addresses':[device['ip']+'/24'],'routes':[{'to':'default','via':device['gateway']}],
                     'nameservers':{'addresses':[device['dns']]}}}}
            files=[{'path':'/etc/cv-lab/secrets.env','permissions':'0600','content':'export LAB_ADMIN_PASSWORD='+shlex.quote(password)+'\n'},
                   {'path':'/opt/cv-lab/setup.sh','permissions':'0700','content':(source/device['file']).read_text()}]
            user={'hostname':name.lower(),'manage_etc_hosts':True,'disable_root':True,'ssh_pwauth':True,
                  'users':[{'name':'labadmin','groups':'sudo','shell':'/bin/bash','sudo':'ALL=(ALL) NOPASSWD:ALL','lock_passwd':False,'passwd':hashed}],
                  'write_files':files,'runcmd':[['bash','/opt/cv-lab/setup.sh']]}
            iso(seeds/device['seed'],user,meta,network)
        # Resolve seeds in the PRIVATE topology, never in the public source.
        topology_file=destination/(spec['id']+'.gns3')
        topology=json.loads(topology_file.read_text())
        for node in topology['topology']['nodes']:
            seed=node['properties'].get('cdrom_image')
            if seed:node['properties']['cdrom_image']=str(seeds/Path(seed).name)
        dump(topology_file,topology)
        (destination/'.prepared-source').write_text(json.loads((source/'project.json').read_text())['sourceSha256']+'\n')
        # These are prepared sources, NOT a claim of applied RouterOS configuration.
        print('Private working project:',destination/(spec['id']+'.gns3'))
        print('Private password saved in .lab-password (0600). DO NOT publish the working folder, seed ISOs or disks.')
        print('Apply CHR configs once using serial Console; Linux role provisioning runs on first boot. See README.md.')
    finally:os.umask(old_umask)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-only',action='store_true')
    parser.add_argument('--images',type=Path,default=Path.home()/'GNS3/images/QEMU')
    parser.add_argument('--destination',type=Path)
    args=parser.parse_args()
    if args.base_only:ensure_base(args.images.expanduser().resolve());return
    source=Path(__file__).resolve().parent
    spec=json.loads((source/'project-spec.json').read_text())
    prepare(source,args.destination or Path.home()/'GNS3/projects/enterprise-labs-v3'/spec['id'],args.images.expanduser().resolve())

if __name__=='__main__':main()
