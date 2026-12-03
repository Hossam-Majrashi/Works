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
  ip saddr 10.0.0.0/8 udp dport { 53, 123, 514 } accept
  ip saddr 10.0.0.0/8 tcp dport 53 accept
  ip saddr 203.0.113.0/24 udp dport 514 accept
  ip saddr { 10.1.99.0/24, 10.1.10.0/24, 10.1.20.0/24, 10.1.21.0/24, 10.1.22.0/24, 10.1.23.0/24, 10.1.24.0/24, 10.2.10.0/24, 10.2.24.0/24, 10.3.10.0/24, 10.3.24.0/24 } tcp dport 445 accept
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
systemctl disable --now systemd-resolved
install -d /etc/dnsmasq.d
cat > /etc/dnsmasq.d/cv-lab.conf <<'CV_EOF'
interface=eth0
bind-dynamic
no-resolv
domain-needed
bogus-priv
local=/test/
host-record=hq-phone-sales.e10.test,10.1.60.60
host-record=hq-phone-finance.e10.test,10.1.60.61
host-record=hq-printer.e10.test,10.1.56.10
host-record=hq-phone-acct.e10.test,10.1.60.62
host-record=hq-phone-hr.e10.test,10.1.60.63
host-record=hq-printer-hr.e10.test,10.1.56.12
host-record=hq-phone-exec.e10.test,10.1.60.64
host-record=hq-sip-phone.e10.test,10.1.60.51
host-record=hq-infra.e10.test,10.1.40.10
host-record=hq-app.e10.test,10.1.40.20
host-record=hq-camera-entry.e10.test,10.1.57.10
host-record=hq-nvr.e10.test,10.1.57.20
host-record=hq-camera-hall.e10.test,10.1.57.11
host-record=hq-pbx.e10.test,10.1.60.10
host-record=hq-voice-probe.e10.test,10.1.60.50
host-record=hq-dmz.e10.test,10.1.80.10
host-record=hq-phone-it.e10.test,10.1.60.66
host-record=hq-ops.e10.test,10.1.99.50
host-record=hq-nms.e10.test,10.1.99.20
host-record=br1-phone-sales.e10.test,10.2.60.60
host-record=br1-printer.e10.test,10.2.56.10
host-record=br1-sip-phone.e10.test,10.2.60.51
host-record=br1-printer-office.e10.test,10.2.56.12
host-record=br1-camera-entry.e10.test,10.2.57.10
host-record=br1-camera-hall.e10.test,10.2.57.11
host-record=br1-phone-it.e10.test,10.2.60.62
host-record=br2-phone-sales.e10.test,10.3.60.60
host-record=br2-printer.e10.test,10.3.56.10
host-record=br2-sip-phone.e10.test,10.3.60.51
host-record=br2-printer-office.e10.test,10.3.56.12
host-record=br2-camera-entry.e10.test,10.3.57.10
host-record=br2-camera-hall.e10.test,10.3.57.11
host-record=br2-phone-it.e10.test,10.3.60.62
host-record=sip-phone.e10.test,10.1.60.60
host-record=printer.e10.test,10.1.56.10
host-record=infra.e10.test,10.1.40.10
host-record=app.e10.test,10.1.40.20
host-record=camera.e10.test,10.1.57.10
host-record=nvr.e10.test,10.1.57.20
host-record=pbx.e10.test,10.1.60.10
host-record=voice-probe.e10.test,10.1.60.50
host-record=dmz.e10.test,10.1.80.10
host-record=ops.e10.test,10.1.99.50
host-record=nms.e10.test,10.1.99.20
host-record=wan.test,198.18.255.1
host-record=portal.e10.test,10.1.80.10
CV_EOF
sync -f /etc/dnsmasq.d/cv-lab.conf
install -d /etc/chrony/conf.d
cat > /etc/chrony/conf.d/cv-lab.conf <<'CV_EOF'
local stratum 10
allow 10.0.0.0/8
# Isolated lab clock, NOT externally verified UTC.
CV_EOF
sync -f /etc/chrony/conf.d/cv-lab.conf
dnsmasq --test
systemctl enable --now dnsmasq chrony
id cvshare >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin cvshare
install -d -o cvshare -g cvshare -m 0770 /srv/cv-share
install -d /etc/samba
cat > /etc/samba/smb.conf <<'CV_EOF'
[global]
server role = standalone server
workgroup = CVLAB
include = /etc/samba/departments.conf
[global]
map to guest = Never
server min protocol = SMB2
smb ports = 445
[company]
path = /srv/cv-share
read only = no
guest ok = no
valid users = cvshare
create mask = 0660
directory mask = 0770
CV_EOF
sync -f /etc/samba/smb.conf
id cvfinance >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin cvfinance
install -d -o cvfinance -g cvfinance -m 0770 /srv/cvfinance
id cvhr >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin cvhr
install -d -o cvhr -g cvhr -m 0770 /srv/cvhr
install -d /etc/samba
cat > /etc/samba/departments.conf <<'CV_EOF'
[finance]
path = /srv/cvfinance
valid users = cvfinance
read only = no
guest ok = no
[hr]
path = /srv/cvhr
valid users = cvhr
read only = no
guest ok = no
CV_EOF
sync -f /etc/samba/departments.conf
python3 - <<'CV_ACCOUNTS'
import os,hmac,hashlib,json,subprocess
from pathlib import Path
accounts={user:hmac.new(os.environ['LAB_ADMIN_PASSWORD'].encode(),user.encode(),hashlib.sha256).hexdigest()[:32] for user in ('cvfinance','cvhr')}
for user,password in accounts.items():subprocess.run(['smbpasswd','-s','-a',user],input=password+'\n'+password+'\n',text=True,check=True)
p=Path('/etc/cv-lab/department-accounts.json');p.write_text(json.dumps(accounts));p.chmod(0o600)
CV_ACCOUNTS
printf "%s\n%s\n" "$LAB_ADMIN_PASSWORD" "$LAB_ADMIN_PASSWORD" | smbpasswd -s -a cvshare
testparm -s
systemctl enable --now smbd
install -d /etc/rsyslog.d
cat > /etc/rsyslog.d/30-cv-receiver.conf <<'CV_EOF'
module(load="imudp")
input(type="imudp" port="514")
$template CVRemote,"/var/log/cv-network/%fromhost-ip%.log"
if ($inputname == "imudp") then { action(type="omfile" dynaFile="CVRemote") stop }
CV_EOF
sync -f /etc/rsyslog.d/30-cv-receiver.conf
systemctl restart rsyslog
install -d /var/lib/cv-lab
printf "%s\n" "Provisioned; acceptance testing still required" > /var/lib/cv-lab/provisioned
sync
