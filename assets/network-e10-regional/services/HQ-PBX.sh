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
  ip saddr 10.0.0.0/8 udp dport { 5060, 10000-10100 } accept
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
install -d /etc/asterisk
cat > /etc/asterisk/pjsip.conf <<'CV_EOF'
[transport-udp]
type=transport
protocol=udp
bind=0.0.0.0:5060
[1001]
type=endpoint
context=cv-lab
disallow=all
allow=ulaw
auth=auth1001
aors=1001
rtp_symmetric=yes
force_rport=yes
rewrite_contact=yes
[auth1001]
type=auth
auth_type=userpass
username=1001
password=CV_LOCAL_SECRET
[1001]
type=aor
max_contacts=1
[1002]
type=endpoint
context=cv-lab
disallow=all
allow=ulaw
auth=auth1002
aors=1002
rtp_symmetric=yes
force_rport=yes
rewrite_contact=yes
[auth1002]
type=auth
auth_type=userpass
username=1002
password=CV_LOCAL_SECRET
[1002]
type=aor
max_contacts=1
[1003]
type=endpoint
context=cv-lab
disallow=all
allow=ulaw
auth=auth1003
aors=1003
rtp_symmetric=yes
force_rport=yes
rewrite_contact=yes
[auth1003]
type=auth
auth_type=userpass
username=1003
password=CV_LOCAL_SECRET
[1003]
type=aor
max_contacts=1
[1110]
type=endpoint
context=cv-lab
disallow=all
allow=ulaw
auth=auth1110
aors=1110
rtp_symmetric=yes
force_rport=yes
rewrite_contact=yes
[auth1110]
type=auth
auth_type=userpass
username=1110
password=CV_LOCAL_SECRET
[1110]
type=aor
max_contacts=1
[1120]
type=endpoint
context=cv-lab
disallow=all
allow=ulaw
auth=auth1120
aors=1120
rtp_symmetric=yes
force_rport=yes
rewrite_contact=yes
[auth1120]
type=auth
auth_type=userpass
username=1120
password=CV_LOCAL_SECRET
[1120]
type=aor
max_contacts=1
[1121]
type=endpoint
context=cv-lab
disallow=all
allow=ulaw
auth=auth1121
aors=1121
rtp_symmetric=yes
force_rport=yes
rewrite_contact=yes
[auth1121]
type=auth
auth_type=userpass
username=1121
password=CV_LOCAL_SECRET
[1121]
type=aor
max_contacts=1
[1122]
type=endpoint
context=cv-lab
disallow=all
allow=ulaw
auth=auth1122
aors=1122
rtp_symmetric=yes
force_rport=yes
rewrite_contact=yes
[auth1122]
type=auth
auth_type=userpass
username=1122
password=CV_LOCAL_SECRET
[1122]
type=aor
max_contacts=1
[1123]
type=endpoint
context=cv-lab
disallow=all
allow=ulaw
auth=auth1123
aors=1123
rtp_symmetric=yes
force_rport=yes
rewrite_contact=yes
[auth1123]
type=auth
auth_type=userpass
username=1123
password=CV_LOCAL_SECRET
[1123]
type=aor
max_contacts=1
[1199]
type=endpoint
context=cv-lab
disallow=all
allow=ulaw
auth=auth1199
aors=1199
rtp_symmetric=yes
force_rport=yes
rewrite_contact=yes
[auth1199]
type=auth
auth_type=userpass
username=1199
password=CV_LOCAL_SECRET
[1199]
type=aor
max_contacts=1
[1210]
type=endpoint
context=cv-lab
disallow=all
allow=ulaw
auth=auth1210
aors=1210
rtp_symmetric=yes
force_rport=yes
rewrite_contact=yes
[auth1210]
type=auth
auth_type=userpass
username=1210
password=CV_LOCAL_SECRET
[1210]
type=aor
max_contacts=1
[1299]
type=endpoint
context=cv-lab
disallow=all
allow=ulaw
auth=auth1299
aors=1299
rtp_symmetric=yes
force_rport=yes
rewrite_contact=yes
[auth1299]
type=auth
auth_type=userpass
username=1299
password=CV_LOCAL_SECRET
[1299]
type=aor
max_contacts=1
[1310]
type=endpoint
context=cv-lab
disallow=all
allow=ulaw
auth=auth1310
aors=1310
rtp_symmetric=yes
force_rport=yes
rewrite_contact=yes
[auth1310]
type=auth
auth_type=userpass
username=1310
password=CV_LOCAL_SECRET
[1310]
type=aor
max_contacts=1
[1399]
type=endpoint
context=cv-lab
disallow=all
allow=ulaw
auth=auth1399
aors=1399
rtp_symmetric=yes
force_rport=yes
rewrite_contact=yes
[auth1399]
type=auth
auth_type=userpass
username=1399
password=CV_LOCAL_SECRET
[1399]
type=aor
max_contacts=1
[probe]
type=endpoint
context=cv-lab
disallow=all
allow=ulaw
[probe-identify]
type=identify
endpoint=probe
match=10.1.60.50/32
CV_EOF
sync -f /etc/asterisk/pjsip.conf
python3 - <<'CV_PY'
from pathlib import Path
import os
p=Path("/etc/asterisk/pjsip.conf")
p.write_text(p.read_text().replace("CV_LOCAL_SECRET",os.environ["LAB_ADMIN_PASSWORD"]))
CV_PY
install -d /etc/asterisk
cat > /etc/asterisk/extensions.conf <<'CV_EOF'
[cv-lab]
exten => 600,1,Answer()
 same => n,Echo()
 same => n,Hangup()
exten => _1XXX,1,Dial(PJSIP/${EXTEN},20)
 same => n,Hangup()
CV_EOF
sync -f /etc/asterisk/extensions.conf
install -d /etc/asterisk
cat > /etc/asterisk/rtp.conf <<'CV_EOF'
[general]
rtpstart=10000
rtpend=10100
CV_EOF
sync -f /etc/asterisk/rtp.conf
chown root:asterisk /etc/asterisk/{pjsip,extensions,rtp}.conf
chmod 640 /etc/asterisk/{pjsip,extensions,rtp}.conf
systemctl enable --now asterisk
install -d /var/lib/cv-lab
printf "%s\n" "Provisioned; acceptance testing still required" > /var/lib/cv-lab/provisioned
sync
