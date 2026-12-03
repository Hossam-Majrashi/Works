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
  ip saddr { 10.1.10.0/24, 10.1.20.0/24, 10.1.21.0/24, 10.1.22.0/24, 10.1.23.0/24, 10.1.24.0/24, 10.1.50.0/24, 10.1.99.0/24, 10.2.10.0/24, 10.2.20.0/24, 10.2.21.0/24, 10.2.22.0/24, 10.2.23.0/24, 10.2.24.0/24, 10.2.50.0/24, 10.2.99.0/24, 10.3.10.0/24, 10.3.20.0/24, 10.3.21.0/24, 10.3.22.0/24, 10.3.23.0/24, 10.3.24.0/24, 10.3.50.0/24, 10.3.99.0/24 } tcp dport 631 accept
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
install -d /etc/cups
cat > /etc/cups/cupsd.conf <<'CV_EOF'
LogLevel warn
Port 631
Listen /run/cups/cups.sock
Browsing Off
WebInterface No
DefaultAuthType Basic
<Location />
  Order deny,allow
  Allow localhost
  Allow from 10.0.0.0/8
</Location>
<Location /admin>
  Order deny,allow
  Allow localhost
</Location>
<Policy default>
  <Limit CUPS-Add-Modify-Printer CUPS-Delete-Printer CUPS-Set-Default>
    AuthType Default
    Require user @SYSTEM
    Order deny,allow
    Allow localhost
  </Limit>
  <Limit All>
    Order deny,allow
    Allow localhost
    Allow from 10.0.0.0/8
  </Limit>
</Policy>
CV_EOF
sync -f /etc/cups/cupsd.conf
printf "\nSystemGroup root lpadmin\n" >> /etc/cups/cups-files.conf
cupsd -t
systemctl enable --now cups
lpadmin -p OFFICE -E -v file:/dev/null -m raw -o job-hold-until-default=indefinite
lpoptions -d OFFICE
# Network spool fixture: hold synthetic jobs for inspection. Never claim physical output.
install -d /var/lib
cat > /var/lib/cv-lab-print.txt <<'CV_EOF'
Synthetic print job. Not a physical printer or confidential company document.
CV_EOF
sync -f /var/lib/cv-lab-print.txt
install -d /var/lib/cv-lab
printf "%s\n" "Provisioned; acceptance testing still required" > /var/lib/cv-lab/provisioned
sync
