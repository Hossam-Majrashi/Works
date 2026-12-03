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
  ip saddr 10.1.57.20 tcp dport 8080 accept
  ip saddr 10.1.99.0/24 tcp dport 8080 accept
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
import base64,json,time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
FRAME=base64.b64decode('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')
LABEL='HQ second floor'
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path=='/health':
   data=json.dumps({'device':LABEL,'synthetic':True,'protocol':'HTTP/MJPEG','physicalCamera':False}).encode()
   self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
  elif self.path=='/snapshot.jpg':
   self.send_response(200);self.send_header('Content-Type','image/jpeg');self.send_header('Content-Length',str(len(FRAME)));self.end_headers();self.wfile.write(FRAME)
  elif self.path=='/stream.mjpg':
   self.send_response(200);self.send_header('Content-Type','multipart/x-mixed-replace; boundary=frame');self.end_headers()
   try:
    while True:
     self.wfile.write(b'--frame\r\nContent-Type: image/jpeg\r\nContent-Length: '+str(len(FRAME)).encode()+b'\r\n\r\n'+FRAME+b'\r\n');self.wfile.flush();time.sleep(1)
   except (OSError,ConnectionError):pass
  else:self.send_error(404)
 def log_message(self,*args):pass
ThreadingHTTPServer(('0.0.0.0',8080),Handler).serve_forever()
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
