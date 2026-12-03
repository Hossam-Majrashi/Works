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
  ip saddr 10.0.0.0/8 udp dport 514 accept
  ip saddr 203.0.113.0/24 udp dport 514 accept
  ip saddr 10.1.99.0/24 tcp dport 9090 accept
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
install -d /etc/rsyslog.d
cat > /etc/rsyslog.d/30-cv-receiver.conf <<'CV_EOF'
module(load="imudp")
input(type="imudp" port="514")
$template CVRemote,"/var/log/cv-network/%fromhost-ip%.log"
if ($inputname == "imudp") then { action(type="omfile" dynaFile="CVRemote") stop }
CV_EOF
sync -f /etc/rsyslog.d/30-cv-receiver.conf
systemctl restart rsyslog
install -d /etc/prometheus
cat > /etc/prometheus/prometheus.yml <<'CV_EOF'
global:
  scrape_interval: 15s
scrape_configs:
  - job_name: linux-lab
    static_configs:
      - targets: ["10.1.60.60:9100", "10.1.60.61:9100", "10.1.56.10:9100", "10.1.60.62:9100", "10.1.60.63:9100", "10.1.56.12:9100", "10.1.60.64:9100", "10.1.60.51:9100", "10.1.40.10:9100", "10.1.40.20:9100", "10.1.57.10:9100", "10.1.57.20:9100", "10.1.57.11:9100", "10.1.60.10:9100", "10.1.60.50:9100", "10.1.80.10:9100", "10.1.60.66:9100", "10.1.99.50:9100", "10.1.99.20:9100", "10.2.60.60:9100", "10.2.56.10:9100", "10.2.60.51:9100", "10.2.56.12:9100", "10.2.57.10:9100", "10.2.57.11:9100", "10.2.60.62:9100", "10.3.60.60:9100", "10.3.56.10:9100", "10.3.60.51:9100", "10.3.56.12:9100", "10.3.57.10:9100", "10.3.57.11:9100", "10.3.60.62:9100"]
CV_EOF
sync -f /etc/prometheus/prometheus.yml
promtool check config /etc/prometheus/prometheus.yml
systemctl enable --now prometheus
install -d /var/lib/cv-lab
printf "%s\n" "Provisioned; acceptance testing still required" > /var/lib/cv-lab/provisioned
sync
