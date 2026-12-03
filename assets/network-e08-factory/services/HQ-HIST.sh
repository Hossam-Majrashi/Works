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
cat > /opt/cv-lab/read-modbus.py <<'CV_EOF'
import socket, struct, json, datetime
with socket.create_connection(('10.1.70.10',502),timeout=3) as s:
    s.sendall(struct.pack('>HHHBBHH',1,0,6,1,3,0,4))
    data=b''
    while len(data)<17:
        part=s.recv(17-len(data))
        if not part: raise RuntimeError('short Modbus reply')
        data+=part
    assert data[:9] == struct.pack('>HHHBBB',1,0,11,1,3,8),repr(data)
    print(json.dumps({'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
                      'synthetic_registers':struct.unpack('>HHHH',data[9:])}))
CV_EOF
sync -f /opt/cv-lab/read-modbus.py
install -d /etc/systemd/system
cat > /etc/systemd/system/cv-historian.service <<'CV_EOF'
[Unit]
After=network-online.target
[Service]
Type=oneshot
DynamicUser=yes
ExecStart=/usr/bin/python3 /opt/cv-lab/read-modbus.py
CV_EOF
sync -f /etc/systemd/system/cv-historian.service
install -d /etc/systemd/system
cat > /etc/systemd/system/cv-historian.timer <<'CV_EOF'
[Unit]
Description=Synthetic Modbus read every minute
[Timer]
OnBootSec=90
OnUnitActiveSec=60
[Install]
WantedBy=timers.target
CV_EOF
sync -f /etc/systemd/system/cv-historian.timer
systemctl daemon-reload
systemctl enable --now cv-historian.timer
install -d /var/lib/cv-lab
printf "%s\n" "Provisioned; acceptance testing still required" > /var/lib/cv-lab/provisioned
sync
