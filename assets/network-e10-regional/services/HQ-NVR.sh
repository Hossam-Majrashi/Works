#!/usr/bin/env bash
# Fresh, isolated Ubuntu lab VM ONLY. Never run on the host or a production server.
set -euo pipefail
[[ $EUID == 0 && -f /etc/cv-lab/secrets.env ]] || { echo 'Run inside the prepared lab guest as root'; exit 1; }
source /etc/cv-lab/secrets.env
[[ ${#LAB_ADMIN_PASSWORD} -ge 16 ]] || exit 1
systemctl disable --now nginx dnsmasq chrony smbd nmbd prometheus prometheus-node-exporter asterisk cups || true
sysctl -w net.ipv6.conf.all.disable_ipv6=1
sysctl -w net.ipv6.conf.default.disable_ipv6=1
install -d /etc/sysctl.d
cat > /etc/sysctl.d/90-cv-lab.conf <<'CV_EOF'
net.ipv6.conf.all.disable_ipv6=1
net.ipv6.conf.default.disable_ipv6=1
net.ipv4.ip_forward=0
CV_EOF
sync -f /etc/sysctl.d/90-cv-lab.conf
install -d /etc
cat > /etc/nftables.conf <<'CV_EOF'
flush ruleset
table inet cv_lab {
 chain input {
 type filter hook input priority 0; policy drop;
  iifname "lo" accept
  ct state established,related accept
  ct state invalid drop
  ip protocol icmp accept
  ip saddr 10.1.99.0/24 tcp dport 22 accept
  ip saddr 10.1.99.20 tcp dport 9100 accept
  ip saddr 10.1.99.0/24 tcp dport 8081 accept
 }
 chain forward { type filter hook forward priority 0; policy drop; }
 chain output { type filter hook output priority 0; policy accept; }
}
CV_EOF
sync -f /etc/nftables.conf
nft -c -f /etc/nftables.conf
nft -f /etc/nftables.conf
systemctl enable nftables
systemctl enable --now prometheus-node-exporter
install -d /opt/cv-lab
cat > /opt/cv-lab/video.py <<'CV_EOF'
import json,threading,time,urllib.request,hashlib,os
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
CAMERAS=[{'name': 'HQ-CAMERA-ENTRY', 'ip': '10.1.57.10'}, {'name': 'HQ-CAMERA-HALL', 'ip': '10.1.57.11'}, {'name': 'BR1-CAMERA-ENTRY', 'ip': '10.2.57.10'}, {'name': 'BR1-CAMERA-HALL', 'ip': '10.2.57.11'}, {'name': 'BR2-CAMERA-ENTRY', 'ip': '10.3.57.10'}, {'name': 'BR2-CAMERA-HALL', 'ip': '10.3.57.11'}]
ROOT=Path('/var/lib/cv-nvr');ROOT.mkdir(exist_ok=True)
state={};lock=threading.Lock()
def collect():
 while True:
  for camera in CAMERAS:
   result={'name':camera['name'],'ip':camera['ip'],'synthetic':True}
   try:
    with urllib.request.urlopen('http://'+camera['ip']+':8080/snapshot.jpg',timeout=3) as r:
     data=r.read(512*1024)
     if r.status!=200 or not data.startswith(b'\xff\xd8') or not data.endswith(b'\xff\xd9'):raise ValueError('Not a complete JPEG snapshot')
    target=ROOT/(camera['name']+'.jpg');tmp=target.with_suffix('.tmp')
    with tmp.open('wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
    tmp.replace(target)
    result.update(ok=True,bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
   except Exception as e:result.update(ok=False,error=type(e).__name__)
   with lock:state[camera['name']]=result
  time.sleep(15)
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path not in ('/','/health'):self.send_error(404);return
  with lock:data=json.dumps({'synthetic':True,'mode':'snapshot-collector-not-security-video-recorder','expected':len(CAMERAS),'cameras':list(state.values())}).encode()
  self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def log_message(self,*args):pass
threading.Thread(target=collect,daemon=True).start()
ThreadingHTTPServer(('0.0.0.0',8081),Handler).serve_forever()
CV_EOF
sync -f /opt/cv-lab/video.py
install -d /etc/systemd/system
cat > /etc/systemd/system/cv-video.service <<'CV_EOF'
[Unit]
Description=Synthetic camera or snapshot collector - no physical surveillance claim
After=network-online.target
Wants=network-online.target
[Service]
ExecStart=/usr/bin/python3 /opt/cv-lab/video.py
DynamicUser=yes
StateDirectory=cv-nvr
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
Restart=on-failure
[Install]
WantedBy=multi-user.target
CV_EOF
sync -f /etc/systemd/system/cv-video.service
systemctl daemon-reload
systemctl enable --now cv-video
install -d /var/lib/cv-lab
printf "%s\n" "Provisioned; acceptance testing still required" > /var/lib/cv-lab/provisioned
sync
