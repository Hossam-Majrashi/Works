"""Offline guest provisioning. Packages must already exist in the prepared base image."""
import json
import shlex
from enterprise_video import JPEG_BASE64,CAMERA_SERVER,NVR_SERVER

MODBUS_SERVER = '''import socketserver, struct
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
'''
MODBUS_CLIENT = '''import socket, struct, json, datetime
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
'''

def file_block(path, body, mode=None):
    result=f"install -d {shlex.quote(str(__import__('pathlib').Path(path).parent))}\ncat > {shlex.quote(path)} <<'CV_EOF'\n{body.rstrip()}\nCV_EOF\n"
    if mode: result+=f'chmod {mode} {shlex.quote(path)}\n'
    result+=f'sync -f {shlex.quote(path)}\n'
    return result

def service_script(device, project, linux):
    role=device['role']; ip=device['ip']; short=project['id'].split('-')[0]
    content='''#!/usr/bin/env bash
# Fresh, isolated Ubuntu lab VM ONLY. Never run on the host or a production server.
set -euo pipefail
[[ $EUID == 0 && -f /etc/cv-lab/secrets.env ]] || { echo 'Run inside the prepared lab guest as root'; exit 1; }
source /etc/cv-lab/secrets.env
[[ ${#LAB_ADMIN_PASSWORD} -ge 16 ]] || exit 1
systemctl disable --now nginx dnsmasq chrony smbd nmbd prometheus prometheus-node-exporter asterisk cups || true
sysctl -w net.ipv6.conf.all.disable_ipv6=1
sysctl -w net.ipv6.conf.default.disable_ipv6=1
'''
    content+=file_block('/etc/sysctl.d/90-cv-lab.conf','net.ipv6.conf.all.disable_ipv6=1\nnet.ipv6.conf.default.disable_ipv6=1\nnet.ipv4.ip_forward=0\n')
    # These host rules complement the RouterOS inter-VLAN policy. Same-VLAN
    # traffic does not cross the perimeter firewall, so it must not be ignored.
    rules=['iifname "lo" accept','ct state established,related accept','ct state invalid drop',
           'ip protocol icmp accept','ip saddr 10.1.99.0/24 tcp dport 22 accept',
           'ip saddr 10.1.99.20 tcp dport 9100 accept']
    if role=='INFRA':
        rules+=['ip saddr 10.0.0.0/8 udp dport { 53, 123, 514 } accept','ip saddr 10.0.0.0/8 tcp dport 53 accept','ip saddr 203.0.113.0/24 udp dport 514 accept']
        if 'files' in project['features']:
            clients=['10.1.99.0/24']+[f'10.{s}.{v}.0/24' for s in range(1,project['sites']+1) for v in ([10,20,21,22,23,24] if s==1 else [10,24])]
            rules+=['ip saddr { '+', '.join(clients)+' } tcp dport 445 accept']
    elif role=='APP':rules+=['ip saddr 10.0.0.0/8 tcp dport 443 accept']
    elif role=='DMZ':rules+=['tcp dport 443 accept']
    elif role=='NMS':rules+=['ip saddr 10.0.0.0/8 udp dport 514 accept','ip saddr 203.0.113.0/24 udp dport 514 accept','ip saddr 10.1.99.0/24 tcp dport 9090 accept']
    elif role=='PBX':rules+=['ip saddr 10.0.0.0/8 udp dport { 5060, 10000-10100 } accept']
    elif role in ('PRINTER','LABEL-PRINTER'):
        clients=[f'10.{s}.{v}.0/24' for s in range(1,project['sites']+1) for v in (10,20,21,22,23,24,50,99)]
        rules+=['ip saddr { '+', '.join(clients)+' } tcp dport 631 accept']
    elif role=='CAMERA':rules+=['ip saddr 10.1.57.20 tcp dport 8080 accept','ip saddr 10.1.99.0/24 tcp dport 8080 accept']
    elif role=='NVR':rules+=['ip saddr 10.1.99.0/24 tcp dport 8081 accept']
    elif role=='OT-SIM':rules+=['ip saddr 10.1.40.30 tcp dport 502 accept']
    nft='flush ruleset\ntable inet cv_lab {\n chain input {\n type filter hook input priority 0; policy drop;\n'+'\n'.join('  '+r for r in rules)+'\n }\n chain forward { type filter hook forward priority 0; policy drop; }\n chain output { type filter hook output priority 0; policy accept; }\n}\n'
    content+=file_block('/etc/nftables.conf',nft)
    content+='nft -c -f /etc/nftables.conf\nnft -f /etc/nftables.conf\nsystemctl enable nftables\nsystemctl enable --now prometheus-node-exporter\n'
    if role=='INFRA':
        records=[f'host-record={d["name"].lower()}.{short}.test,{d["ip"]}' for d in linux if d['role']!='EXT-PROBE']
        aliases={}
        for d in linux:
            if d['role']!='EXT-PROBE':aliases.setdefault(d['role'].lower(),d['ip'])
        records += [f'host-record={role}.{short}.test,{addr}' for role,addr in aliases.items()]
        records+=['host-record=wan.test,198.18.255.1']
        if 'DMZ' in project['roles']:records+= [f'host-record=portal.{short}.test,10.1.80.10']
        content+='systemctl disable --now systemd-resolved\n'
        content+=file_block('/etc/dnsmasq.d/cv-lab.conf','\n'.join(['interface=eth0','bind-dynamic','no-resolv','domain-needed','bogus-priv','local=/test/',*records]))
        content+=file_block('/etc/chrony/conf.d/cv-lab.conf','local stratum 10\nallow 10.0.0.0/8\n# Isolated lab clock, NOT externally verified UTC.')
        content+='dnsmasq --test\nsystemctl enable --now dnsmasq chrony\n'
        if 'files' in project['features']:
            content+='id cvshare >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin cvshare\ninstall -d -o cvshare -g cvshare -m 0770 /srv/cv-share\n'
            content+=file_block('/etc/samba/smb.conf','''[global]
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
''')
            for account in ('cvfinance','cvhr'):
                content+=f'id {account} >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin {account}\ninstall -d -o {account} -g {account} -m 0770 /srv/{account}\n'
            content+=file_block('/etc/samba/departments.conf','[finance]\npath = /srv/cvfinance\nvalid users = cvfinance\nread only = no\nguest ok = no\n[hr]\npath = /srv/cvhr\nvalid users = cvhr\nread only = no\nguest ok = no\n')
            content+='''python3 - <<'CV_ACCOUNTS'
import os,hmac,hashlib,json,subprocess
from pathlib import Path
accounts={user:hmac.new(os.environ['LAB_ADMIN_PASSWORD'].encode(),user.encode(),hashlib.sha256).hexdigest()[:32] for user in ('cvfinance','cvhr')}
for user,password in accounts.items():subprocess.run(['smbpasswd','-s','-a',user],input=password+'\\n'+password+'\\n',text=True,check=True)
p=Path('/etc/cv-lab/department-accounts.json');p.write_text(json.dumps(accounts));p.chmod(0o600)
CV_ACCOUNTS
'''
            content+='printf "%s\\n%s\\n" "$LAB_ADMIN_PASSWORD" "$LAB_ADMIN_PASSWORD" | smbpasswd -s -a cvshare\ntestparm -s\nsystemctl enable --now smbd\n'
    if role in ('INFRA','NMS'):
        content+=file_block('/etc/rsyslog.d/30-cv-receiver.conf','module(load="imudp")\ninput(type="imudp" port="514")\n$template CVRemote,"/var/log/cv-network/%fromhost-ip%.log"\nif ($inputname == "imudp") then { action(type="omfile" dynaFile="CVRemote") stop }')
        content+='systemctl restart rsyslog\n'
    if role in ('APP','DMZ'):
        content+='install -d /etc/nginx/cv-tls\nopenssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj /CN='+('portal' if role=='DMZ' else 'app')+'.'+short+'.test -keyout /etc/nginx/cv-tls/key.pem -out /etc/nginx/cv-tls/cert.pem\nchmod 600 /etc/nginx/cv-tls/key.pem\nrm -f /etc/nginx/sites-enabled/default\n'
        content+=file_block('/etc/nginx/sites-enabled/cv-lab','server { listen 443 ssl; ssl_certificate /etc/nginx/cv-tls/cert.pem; ssl_certificate_key /etc/nginx/cv-tls/key.pem; root /var/www/html; add_header X-Content-Type-Options nosniff; }')
        content+=file_block('/var/www/html/index.html',f'<!doctype html><html lang="en"><title>{project["id"]} connectivity fixture</title><h1>{project["id"]} / {role}</h1><p>Synthetic connectivity fixture. Not an ERP, medical record, WMS or payment application.</p></html>')
        content+='nginx -t\nsystemctl enable --now nginx\n'
    if role=='NMS':
        targets=[d['ip']+':9100' for d in linux if d['role']!='EXT-PROBE']
        content+=file_block('/etc/prometheus/prometheus.yml','global:\n  scrape_interval: 15s\nscrape_configs:\n  - job_name: linux-lab\n    static_configs:\n      - targets: '+json.dumps(targets)+'\n')
        content+='promtool check config /etc/prometheus/prometheus.yml\nsystemctl enable --now prometheus\n'
    if role=='PBX':
        pjsip='[transport-udp]\ntype=transport\nprotocol=udp\nbind=0.0.0.0:5060\n'
        for ext in sorted({str(1000+s) for s in range(1,max(2,project['sites'])+1)} | {str(d['extension']) for d in linux if d['role']=='SIP-PHONE'}):
            pjsip+=f'[{ext}]\ntype=endpoint\ncontext=cv-lab\ndisallow=all\nallow=ulaw\nauth=auth{ext}\naors={ext}\nrtp_symmetric=yes\nforce_rport=yes\nrewrite_contact=yes\n[auth{ext}]\ntype=auth\nauth_type=userpass\nusername={ext}\npassword=CV_LOCAL_SECRET\n[{ext}]\ntype=aor\nmax_contacts=1\n'
        pjsip+='[probe]\ntype=endpoint\ncontext=cv-lab\ndisallow=all\nallow=ulaw\n[probe-identify]\ntype=identify\nendpoint=probe\nmatch=10.1.60.50/32\n'
        content+=file_block('/etc/asterisk/pjsip.conf',pjsip)
        content+='python3 - <<\'CV_PY\'\nfrom pathlib import Path\nimport os\np=Path("/etc/asterisk/pjsip.conf")\np.write_text(p.read_text().replace("CV_LOCAL_SECRET",os.environ["LAB_ADMIN_PASSWORD"]))\nCV_PY\n'
        content+=file_block('/etc/asterisk/extensions.conf','[cv-lab]\nexten => 600,1,Answer()\n same => n,Echo()\n same => n,Hangup()\nexten => _1XXX,1,Dial(PJSIP/${EXTEN},20)\n same => n,Hangup()')
        content+=file_block('/etc/asterisk/rtp.conf','[general]\nrtpstart=10000\nrtpend=10100\n')
        content+='chown root:asterisk /etc/asterisk/{pjsip,extensions,rtp}.conf\nchmod 640 /etc/asterisk/{pjsip,extensions,rtp}.conf\nsystemctl enable --now asterisk\n'
    if role in ('PRINTER','LABEL-PRINTER'):
        queue='LABELS' if role=='LABEL-PRINTER' else 'OFFICE'
        content+=file_block('/etc/cups/cupsd.conf','''LogLevel warn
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
''')
        content+='printf "\\nSystemGroup root lpadmin\\n" >> /etc/cups/cups-files.conf\ncupsd -t\nsystemctl enable --now cups\n'
        content+=f'lpadmin -p {queue} -E -v file:/dev/null -m raw -o job-hold-until-default=indefinite\nlpoptions -d {queue}\n# Network spool fixture: hold synthetic jobs for inspection. Never claim physical output.\n'
        content+=file_block('/var/lib/cv-lab-print.txt','Synthetic print job. Not a physical printer or confidential company document.')
    if role=='SIP-PHONE':
        extension=str(device.get('extension',1000+int(ip.split('.')[1])))
        scenario='''<?xml version="1.0" encoding="ISO-8859-1" ?>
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
'''
        content+=file_block('/opt/cv-lab/register.xml',scenario)
        content+=file_block('/opt/cv-lab/register-phone.sh',f'#!/usr/bin/env bash\nset -euo pipefail\nsource /etc/cv-lab/secrets.env\nexec sipp 10.1.60.10:5060 -sf /opt/cv-lab/register.xml -i {ip} -p 5062 -s {extension} -au {extension} -ap "$LAB_ADMIN_PASSWORD" -m 1 -nostdin -timeout 12s\n','700')
        content+=file_block('/etc/systemd/system/cv-phone.service','[Unit]\nAfter=network-online.target\n[Service]\nType=oneshot\nWorkingDirectory=/var/lib/cv-lab\nExecStart=/opt/cv-lab/register-phone.sh\n')
        content+=file_block('/etc/systemd/system/cv-phone.timer','[Unit]\nDescription=Refresh synthetic SIP registration\n[Timer]\nOnBootSec=90\nOnUnitActiveSec=120\n[Install]\nWantedBy=timers.target\n')
        content+='install -d /var/lib/cv-lab\nsystemctl daemon-reload\nsystemctl enable --now cv-phone.timer\n'
    if role in ('CAMERA','NVR'):
        script=CAMERA_SERVER.replace('CV_JPEG',repr(JPEG_BASE64)).replace('CV_LABEL',repr(device.get('cameraLabel',device['name']))) if role=='CAMERA' else NVR_SERVER.replace('CV_CAMERAS',repr([{'name':d['name'],'ip':d['ip']} for d in linux if d['role']=='CAMERA']))
        content+=file_block('/opt/cv-lab/video.py',script)
        content+=file_block('/etc/systemd/system/cv-video.service','[Unit]\nDescription=Synthetic camera or snapshot collector - no physical surveillance claim\nAfter=network-online.target\nWants=network-online.target\n[Service]\nExecStart=/usr/bin/python3 /opt/cv-lab/video.py\nDynamicUser=yes\nStateDirectory=cv-nvr\nNoNewPrivileges=yes\nProtectSystem=strict\nProtectHome=yes\nRestart=on-failure\n[Install]\nWantedBy=multi-user.target\n')
        content+='systemctl daemon-reload\nsystemctl enable --now cv-video\n'
    if role=='OT-SIM':
        content+=file_block('/opt/cv-lab/modbus-server.py',MODBUS_SERVER)
        content+=file_block('/etc/systemd/system/cv-modbus.service','[Unit]\nAfter=network-online.target\nWants=network-online.target\n[Service]\nExecStart=/usr/bin/python3 /opt/cv-lab/modbus-server.py\nDynamicUser=yes\nAmbientCapabilities=CAP_NET_BIND_SERVICE\nNoNewPrivileges=yes\nProtectSystem=strict\nProtectHome=yes\nRestart=on-failure\n[Install]\nWantedBy=multi-user.target\n')
        content+='systemctl daemon-reload\nsystemctl enable --now cv-modbus\n'
    if role=='HIST':
        content+=file_block('/opt/cv-lab/read-modbus.py',MODBUS_CLIENT)
        content+=file_block('/etc/systemd/system/cv-historian.service','[Unit]\nAfter=network-online.target\n[Service]\nType=oneshot\nDynamicUser=yes\nExecStart=/usr/bin/python3 /opt/cv-lab/read-modbus.py\n')
        content+=file_block('/etc/systemd/system/cv-historian.timer','[Unit]\nDescription=Synthetic Modbus read every minute\n[Timer]\nOnBootSec=90\nOnUnitActiveSec=60\n[Install]\nWantedBy=timers.target\n')
        content+='systemctl daemon-reload\nsystemctl enable --now cv-historian.timer\n'
    content+='install -d /var/lib/cv-lab\nprintf "%s\\n" "Provisioned; acceptance testing still required" > /var/lib/cv-lab/provisioned\nsync\n'
    return content
