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
cat > /opt/cv-lab/register.xml <<'CV_EOF'
<?xml version="1.0" encoding="ISO-8859-1" ?>
<!DOCTYPE scenario SYSTEM "sipp.dtd">
<scenario name="Authenticated SIP handset registration fixture">
<send retrans="500"><![CDATA[
REGISTER sip:[remote_ip]:[remote_port] SIP/2.0
Via: SIP/2.0/[transport] [local_ip]:[local_port];branch=[branch]
From: <sip:[service]@[remote_ip]>;tag=[call_number]
To: <sip:[service]@[remote_ip]>
Call-ID: [call_id]
CSeq: 1 REGISTER
Contact: <sip:[service]@[local_ip]:[local_port]>
Expires: 300
Max-Forwards: 70
Content-Length: 0

]]></send>
<recv response="401" auth="true" />
<send retrans="500"><![CDATA[
REGISTER sip:[remote_ip]:[remote_port] SIP/2.0
Via: SIP/2.0/[transport] [local_ip]:[local_port];branch=[branch]
From: <sip:[service]@[remote_ip]>;tag=[call_number]
To: <sip:[service]@[remote_ip]>
Call-ID: [call_id]
CSeq: 2 REGISTER
Contact: <sip:[service]@[local_ip]:[local_port]>
[authentication]
Expires: 300
Max-Forwards: 70
Content-Length: 0

]]></send>
<recv response="200" />
<pause milliseconds="1000" />
</scenario>
CV_EOF
sync -f /opt/cv-lab/register.xml
install -d /opt/cv-lab
cat > /opt/cv-lab/register-phone.sh <<'CV_EOF'
#!/usr/bin/env bash
set -euo pipefail
source /etc/cv-lab/secrets.env
exec sipp 10.1.60.10:5060 -sf /opt/cv-lab/register.xml -i 10.3.60.51 -p 5062 -s 1003 -au 1003 -ap "$LAB_ADMIN_PASSWORD" -m 1 -nostdin -timeout 12s
CV_EOF
chmod 700 /opt/cv-lab/register-phone.sh
sync -f /opt/cv-lab/register-phone.sh
install -d /etc/systemd/system
cat > /etc/systemd/system/cv-phone.service <<'CV_EOF'
[Unit]
After=network-online.target
[Service]
Type=oneshot
WorkingDirectory=/var/lib/cv-lab
ExecStart=/opt/cv-lab/register-phone.sh
CV_EOF
sync -f /etc/systemd/system/cv-phone.service
install -d /etc/systemd/system
cat > /etc/systemd/system/cv-phone.timer <<'CV_EOF'
[Unit]
Description=Refresh synthetic SIP registration
[Timer]
OnBootSec=90
OnUnitActiveSec=120
[Install]
WantedBy=timers.target
CV_EOF
sync -f /etc/systemd/system/cv-phone.timer
install -d /var/lib/cv-lab
systemctl daemon-reload
systemctl enable --now cv-phone.timer
install -d /var/lib/cv-lab
printf "%s\n" "Provisioned; acceptance testing still required" > /var/lib/cv-lab/provisioned
sync
