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
  ip saddr 10.1.40.30 tcp dport 502 accept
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
cat > /opt/cv-lab/modbus-server.py <<'CV_EOF'
import socketserver, struct
class ReadOnly(socketserver.BaseRequestHandler):
    def handle(self):
        def exact(n):
            data = b''
            while len(data) < n:
                part = self.request.recv(n-len(data))
                if not part: raise EOFError
                data += part
            return data
        self.request.settimeout(10)
        try:
            while True:
                header = exact(7)
                transaction, protocol, length, unit = struct.unpack('>HHHB', header)
                if protocol != 0 or not 2 <= length <= 254: return
                pdu = exact(length-1)
                function = pdu[0]
                if function == 3 and len(pdu) == 5:
                    start, count = struct.unpack('>HH', pdu[1:])
                    if 1 <= count <= 100 and start+count <= 100:
                        registers = [170+i for i in range(start, start+count)]
                        response = bytes([3, 2*count])+struct.pack('>'+'H'*count,*registers)
                    else: response = bytes([0x83, 2])
                else: response = bytes([function | 0x80, 1])
                self.request.sendall(struct.pack('>HHHB', transaction,0,len(response)+1,unit)+response)
        except (EOFError, OSError): pass
class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
with Server(('0.0.0.0',502),ReadOnly) as server: server.serve_forever()
CV_EOF
sync -f /opt/cv-lab/modbus-server.py
install -d /etc/systemd/system
cat > /etc/systemd/system/cv-modbus.service <<'CV_EOF'
[Unit]
After=network-online.target
Wants=network-online.target
[Service]
ExecStart=/usr/bin/python3 /opt/cv-lab/modbus-server.py
DynamicUser=yes
AmbientCapabilities=CAP_NET_BIND_SERVICE
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
Restart=on-failure
[Install]
WantedBy=multi-user.target
CV_EOF
sync -f /etc/systemd/system/cv-modbus.service
systemctl daemon-reload
systemctl enable --now cv-modbus
install -d /var/lib/cv-lab
printf "%s\n" "Provisioned; acceptance testing still required" > /var/lib/cv-lab/provisioned
sync
