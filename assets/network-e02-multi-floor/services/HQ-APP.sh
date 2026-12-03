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
  ip saddr 10.0.0.0/8 tcp dport 443 accept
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
install -d /etc/nginx/cv-tls
openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj /CN=app.e02.test -keyout /etc/nginx/cv-tls/key.pem -out /etc/nginx/cv-tls/cert.pem
chmod 600 /etc/nginx/cv-tls/key.pem
rm -f /etc/nginx/sites-enabled/default
install -d /etc/nginx/sites-enabled
cat > /etc/nginx/sites-enabled/cv-lab <<'CV_EOF'
server { listen 443 ssl; ssl_certificate /etc/nginx/cv-tls/cert.pem; ssl_certificate_key /etc/nginx/cv-tls/key.pem; root /var/www/html; add_header X-Content-Type-Options nosniff; }
CV_EOF
sync -f /etc/nginx/sites-enabled/cv-lab
install -d /var/www/html
cat > /var/www/html/index.html <<'CV_EOF'
<!doctype html><html lang="en"><title>e02-multi-floor connectivity fixture</title><h1>e02-multi-floor / APP</h1><p>Synthetic connectivity fixture. Not an ERP, medical record, WMS or payment application.</p></html>
CV_EOF
sync -f /var/www/html/index.html
nginx -t
systemctl enable --now nginx
install -d /var/lib/cv-lab
printf "%s\n" "Provisioned; acceptance testing still required" > /var/lib/cv-lab/provisioned
sync
