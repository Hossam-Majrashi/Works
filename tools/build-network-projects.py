#!/usr/bin/env python3
"""Rebuild the junior-level portfolio, diagrams and reopenable GNS3 source bundles.
No proprietary RouterOS disk or credentials are distributed by this generator.
"""
from pathlib import Path
import html
import hashlib
import json
import uuid
import zipfile
from network_command_guide import REFERENCE, REFERENCE_NOTES, build_guide, render_text

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE / 'assets/network-projects'
VERSION = '7.20.4'
IMAGE = f'chr-{VERSION}.img'

def uid(s):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'hossam-network-labs/' + s))

def esc(s):
    return html.escape(str(s), quote=True)

# Each increment adds an operational requirement, not an arbitrary device count.
SPECS = [
    ('office-lan', 'شبكة مكتب صغيرة', 'Small office LAN', 'توصيل جهازَي موظفين بسويتش واحد وفهم الاتصال داخل الشبكة المحلية.', 'LAN • Ethernet • Ping', 'أبدأ بالتوصيلات واختبار الاتصال، دون راوتر أو إنترنت.', [([10,10],1)], False),
    ('addressing', 'العناوين وتشخيص الاتصال', 'Addressing & troubleshooting', 'إضافة محطة موظف ثالثة بعنوان ثابت، وتوثيق العناوين وتشخيص خطأ القناع أو العنوان المكرر.', 'IPv4 • Subnet • ARP', 'أنتقل من توصيل الأجهزة إلى فهم سبب نجاح الاتصال أو فشله.', [([10,10,10],1)], False),
    ('dhcp', 'توزيع العناوين تلقائيًا', 'Automatic addressing', 'مكتب صغير يحتاج توزيع العناوين دون إدخالها يدويًا على كل جهاز.', 'DHCP • Gateway • Leases', 'أضيف راوترًا وخدمة DHCP وأقارن الإعداد اليدوي بالتلقائي.', [([10,10,10],1)], True),
    ('department-vlans', 'فصل قسمي الإدارة والمبيعات', 'Department VLANs', 'فصل نطاقَي البث لقسمين مع إبقاء الاتصال بينهما متاحًا في هذه المرحلة التعليمية.', '802.1Q • Access • Trunk', 'أتعلم VLAN وTrunk أولًا؛ الفصل الأمني يأتي في المشروع التالي.', [([10,10,20,20],1)], True),
    ('access-policy', 'صلاحيات الاتصال بين الأقسام', 'Inter-department policy', 'إضافة جهاز دعم فني وشبكة إدارة، ومنع الاتصال غير المصرح به بين المبيعات والإدارة.', 'Firewall • Management VLAN', 'أحوّل الفصل المنطقي إلى قواعد وصول، ثم أختبر السماح والمنع.', [([10,10,20,20,99],1)], True),
    ('guest-network', 'شبكة ضيوف معزولة', 'Isolated guest network', 'إضافة منفذ ضيوف منفصل عن أجهزة الموظفين، دون الادعاء بمحاكاة تغطية Wi-Fi.', 'Guest VLAN • Least privilege', 'أضيف مستخدمًا غير موثوق، وأمنع وصوله للشبكات الداخلية والإدارة.', [([10,10,20,20,30,99],1)], True),
    ('branch-routing', 'ربط المقر بفرع صغير', 'Head office & branch', 'شركة صغيرة لها مقر وفرع، بينهما وصلة خاصة افتراضية وتوجيه ثابت واضح.', 'Static routes • WAN • Traceroute', 'أنتقل إلى شبكتين مختلفتين وأتعلم مسار الذهاب والعودة.', [([10,20,99,10],1),([10,99],1)], True),
    ('internet-edge', 'بوابة الإنترنت التجريبية', 'Simulated internet edge', 'إضافة مزوّد تجريبي للمقر والفرع، مع NAT وDNS؛ لا اتصال بالإنترنت الحقيقي.', 'NAT • DNS • Default route', 'أفصل الاتصال الداخلي عن الخروج الخارجي، وأفحص ترجمة العناوين.', [([10,20,30,99,10],1),([10,99],1)], True),
    ('branch-vpn', 'نفق آمن لربط الفرع', 'Encrypted branch tunnel', 'استبدال الوصلة الخاصة بنفق WireGuard عبر شبكة المزوّد التجريبية، وتوصيل غرفة عمل ثانية في المقر بسويتش إضافي.', 'WireGuard • Routing • Keys', 'أضيف التشفير وإدارة المفاتيح بعد إتقان التوجيه والجدار الناري.', [([10,20,30,99,10],2),([10,20,99],1)], True),
    ('small-company', 'مشروع تجميعي لشركة صغيرة', 'Small company capstone', 'مقر وفرع وأقسام وضيوف واتصال مشفر، مع سجل عناوين ونسخ احتياطي ومتابعة أعطال أساسية.', 'Documentation • Backup • Netwatch', 'أجمع ما سبق وأضيف تسليمًا منظمًا وخطة استرجاع، لا تقنيات مستوى خبير.', [([10,20,30,99,10,20,10],2),([10,20,99],1)], True),
]
VLAN_NAMES = {10:'ADMIN',20:'SALES',30:'GUEST',99:'MGMT'}
MANIFEST=[]
PROOF_PATH=ROOT/'runtime-verification.json'
VERIFICATION=json.loads(PROOF_PATH.read_text(encoding='utf-8')) if PROOF_PATH.exists() else {}

def base_config(name):
    return [
        '# RouterOS 7.20.4 — fresh CHR only; apply ONCE using serial Console.',
        '# Before pasting: :global LabPassword "YOUR_OWN_16+_CHAR_PASSWORD"',
        ':global LabPassword',
        ':if ([:len $LabPassword] < 16) do={ :error "Set LabPassword (16+ characters) first" }',
        f'/system identity set name={name}',
        '/user set [find name=admin] password=$LabPassword',
        '/ip service disable [find where dynamic=no]',
        '/ip dhcp-client remove [find]',
        '/tool bandwidth-server set enabled=no',
        '/tool romon set enabled=no',
        '# Network management disabled; GNS3 serial console remains available.',
        '/tool mac-server set allowed-interface-list=none',
        '/tool mac-server mac-winbox set allowed-interface-list=none',
        '/ip neighbor discovery-settings set discover-interface-list=none',
        '# IPv6 is outside this IPv4-only lab; disable it to avoid a policy bypass.',
        '/ipv6 settings set disable-ipv6=yes',
    ]

def generate(level, spec):
    slug,title,en,desc,skills,delta,sites,routed=spec
    ident=f'{level:02d}-{slug}'
    folder=SITE/'assets'/('network-'+ident)
    folder.mkdir(parents=True,exist_ok=True)
    nodes=[]; links=[]; configs={}; checks=[]; plan=[]; devices=[]
    siteinfo=[]
    def node(name,kind,x,y):
        n={'node_id':uid(ident+'/'+name),'name':name,'node_type':'vpcs' if kind=='pc' else 'qemu',
           'compute_id':'local','console_type':'telnet','console_auto_start':False,'x':x,'y':y,'z':1,
           'symbol':':/symbols/vpcs_guest.svg' if kind=='pc' else (':/symbols/ethernet_switch.svg' if kind=='switch' else ':/symbols/router.svg'),
           'label':{'text':name,'x':-25,'y':-28,'rotation':0,'style':'font-family: TypeWriter;font-size: 10.0;font-weight: bold;fill: #18223c;fill-opacity: 1.0;'},
           'properties': {'startup_script':''} if kind=='pc' else {'qemu_path':'qemu-system-x86_64','hda_disk_image':IMAGE,'hda_disk_interface':'virtio','ram':256,'cpus':1,'adapters':8,'adapter_type':'virtio-net-pci','platform':'x86_64','linked_clone':True,'boot_priority':'c','options':'','process_priority':'normal','on_close':'power_off','usage':'Fresh MikroTik CHR. Apply configs/<name>.rsc from README; no automatic RouterOS provisioning.'}}
        nodes.append(n)
        devices.append({'name':name,'kind':kind,'file':f'configs/{name}.vpc' if kind=='pc' else f'configs/{name}.rsc'})
        return n
    def connect(a,ap,b,bp):
        links.append({'link_id':uid(ident+'/'+a['name']+f'/{ap}/'+b['name']+f'/{bp}'),'nodes':[{'node_id':a['node_id'],'adapter_number':ap,'port_number':0},{'node_id':b['node_id'],'adapter_number':bp,'port_number':0}]})
    for si,(hostvlans,nsw) in enumerate(sites,1):
        sx=(si-1)*740
        vlans=sorted(set(hostvlans))
        mgmt=99 if 99 in vlans else 10
        router=node(f'{"HQ" if si==1 else "BR"}-R1','router',sx, -260) if routed else None
        switches=[node(f'{"HQ" if si==1 else "BR"}-SW{j+1}','switch',sx+j*300,-70) for j in range(nsw)]
        swports=[[] for _ in switches]
        if router: connect(router,0,switches[0],0)
        if nsw==2: connect(switches[0],7,switches[1],0)
        for hi,vlan in enumerate(hostvlans):
            swi=hi%nsw; port=1+len(swports[swi])
            name=f'{"HQ" if si==1 else "BR"}-{VLAN_NAMES[vlan]}-{sum(1 for v in hostvlans[:hi+1] if v==vlan)}'
            pc=node(name,'pc',sx-160+(hi%4)*160,130+(hi//4)*150)
            connect(switches[swi],port,pc,0)
            swports[swi].append((port+1,vlan,name))
            address=f'10.{si}.{vlan}.{101+hi}'
            pcconfig=[f'set pcname {name}']
            if level>=3: pcconfig+=['ip dhcp']
            else: pcconfig += [f'ip {address}/24']
            pcconfig += ['save']
            configs[name]='\n'.join(pcconfig)+'\n'
            pc['properties']['startup_script']='\n'.join(pcconfig[:-1])+'\n'
            plan.append({'device':name,'interface':'eth0','network':f'10.{si}.{vlan}.0/24','address':'DHCP (.100–.199)' if level>=3 else address,'vlan':vlan})
        for swi,sw in enumerate(switches):
            c=base_config(sw['name'])
            if level<4:
                c+=['/interface bridge add name=br-lan protocol-mode=rstp']
                used=([1] if router else [])+[p for p,_,_ in swports[swi]]
                for p in used: c += [f'/interface bridge port add bridge=br-lan interface=ether{p}']
                c += [f'/ip address add address=10.{si}.10.{10+swi}/24 interface=br-lan']
            else:
                c += ['/interface bridge add name=br-lan protocol-mode=rstp vlan-filtering=no',
                      '/interface bridge port add bridge=br-lan interface=ether1 frame-types=admit-only-vlan-tagged ingress-filtering=yes']
                if nsw==2 and swi==0: c+=['/interface bridge port add bridge=br-lan interface=ether8 frame-types=admit-only-vlan-tagged ingress-filtering=yes']
                for p,v,_ in swports[swi]: c += [f'/interface bridge port add bridge=br-lan interface=ether{p} pvid={v} ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes bpdu-guard=yes']
                for v in vlans:
                    tagged='br-lan,ether1'+(',ether8' if nsw==2 and swi==0 else '')
                    untagged=','.join(f'ether{p}' for p,pv,_ in swports[swi] if pv==v)
                    c += [f'/interface bridge vlan add bridge=br-lan vlan-ids={v} tagged={tagged}'+(f' untagged={untagged}' if untagged else '')]
                c += [f'/interface vlan add name=mgmt interface=br-lan vlan-id={mgmt}',f'/ip address add address=10.{si}.{mgmt}.{10+swi}/24 interface=mgmt','/interface bridge set br-lan vlan-filtering=yes']
            if router: c += [f'/ip route add dst-address=0.0.0.0/0 gateway=10.{si}.{mgmt}.1']
            if level>=5:
                c += ['/ip firewall filter add chain=input connection-state=established,related action=accept', '/ip firewall filter add chain=input connection-state=invalid action=drop',f'/ip firewall filter add chain=input src-address=10.{si}.{mgmt}.0/24 protocol=icmp action=accept','/ip firewall filter add chain=input action=drop comment="Protect switch management"']
            c += ['/interface bridge port print without-paging','/interface bridge vlan print without-paging','/ip address print without-paging']
            configs[sw['name']]='\n'.join(c)+'\n'
            plan.append({'device':sw['name'],'interface':'mgmt' if level>=4 else 'br-lan','network':f'10.{si}.{mgmt}.0/24','address':f'10.{si}.{mgmt}.{10+swi}/24','vlan':mgmt})
        if router:
            c=base_config(router['name'])
            c += ['/interface list add name=LAN','/interface list add name=WAN','/interface list add name=SITE']
            for v in vlans:
                iface=f'vlan{v}' if level>=4 else 'ether1'
                if level>=4: c += [f'/interface vlan add name={iface} interface=ether1 vlan-id={v}']
                c += [f'/interface list member add list=LAN interface={iface}',f'/ip address add address=10.{si}.{v}.1/24 interface={iface}',f'/ip pool add name=pool{v} ranges=10.{si}.{v}.100-10.{si}.{v}.199',f'/ip dhcp-server add name=dhcp{v} interface={iface} address-pool=pool{v} lease-time=8h disabled=no',f'/ip dhcp-server network add address=10.{si}.{v}.0/24 gateway=10.{si}.{v}.1 dns-server=10.{si}.{v}.1']
                plan.append({'device':router['name'],'interface':iface,'network':f'10.{si}.{v}.0/24','address':f'10.{si}.{v}.1/24','vlan':v})
            c += ['/ip dns set allow-remote-requests=yes', '# DNS lab record only; no public resolver or live internet dependency.', '/ip dns static add name=training.example.test address=203.0.113.10']
            if level>=7:
                if level<=8:
                    linkiface='ether2' if level==7 else 'ether3'
                    addr='10.255.0.1' if si==1 else '10.255.0.2'
                    peer='10.255.0.2' if si==1 else '10.255.0.1'
                    remote=2 if si==1 else 1
                    c += [f'/ip address add address={addr}/30 interface={linkiface}',f'/interface list member add list=SITE interface={linkiface}',f'/ip route add dst-address=10.{remote}.0.0/16 gateway={peer} comment="Branch private link"']
                else:
                    c += ['/interface wireguard add name=wg-branch listen-port=51820 mtu=1420',f'/ip address add address=10.254.0.{si}/30 interface=wg-branch','/interface list member add list=SITE interface=wg-branch','# Apply vpn-peers.rsc AFTER exchanging public keys. Never copy private keys.']
            if level>=8:
                wan='192.0.2.2' if si==1 else '198.51.100.2'
                gw='192.0.2.1' if si==1 else '198.51.100.1'
                c += [f'/ip address add address={wan}/30 interface=ether2','/interface list member add list=WAN interface=ether2',f'/ip route add dst-address=0.0.0.0/0 gateway={gw}', '/ip firewall nat add chain=srcnat out-interface-list=WAN action=masquerade comment="Simulated internet only"']
            if level>=5:
                c += ['/ip firewall filter add chain=input connection-state=established,related action=accept', '/ip firewall filter add chain=input connection-state=invalid action=drop', '/ip firewall filter add chain=input in-interface-list=LAN protocol=udp dst-port=67 action=accept comment="DHCP"', '/ip firewall filter add chain=input in-interface-list=LAN protocol=udp dst-port=53 action=accept comment="DNS UDP"', '/ip firewall filter add chain=input in-interface-list=LAN protocol=tcp dst-port=53 action=accept comment="DNS TCP"',f'/ip firewall filter add chain=input src-address=10.{si}.99.0/24 in-interface=vlan99 protocol=icmp action=accept comment="Management ping"']
                if level>=9:
                    peerwan='198.51.100.2' if si==1 else '192.0.2.2'
                    c += [f'/ip firewall filter add chain=input in-interface-list=WAN src-address={peerwan} protocol=udp dst-port=51820 action=accept comment="WireGuard peer only"','/ip firewall filter add chain=input in-interface=wg-branch protocol=icmp action=accept']
                c += ['/ip firewall filter add chain=input action=drop comment="Default deny input"', '/ip firewall filter add chain=forward connection-state=established,related action=accept', '/ip firewall filter add chain=forward connection-state=invalid action=drop']
                if level>=6:
                    c += ['/ip firewall address-list add list=PRIVATE address=10.0.0.0/8','/ip firewall address-list add list=PRIVATE address=172.16.0.0/12','/ip firewall address-list add list=PRIVATE address=192.168.0.0/16']
                    if 30 in vlans: c += [f'/ip firewall filter add chain=forward src-address=10.{si}.30.0/24 dst-address-list=PRIVATE action=drop comment="Guests cannot access private networks"']
                if level>=9: c += [f'/ip firewall filter add chain=forward src-address=10.{si}.0.0/16 dst-address=10.{2 if si==1 else 1}.0.0/16 out-interface-list=WAN action=drop comment="No cleartext branch fallback"']
                c += [f'/ip firewall filter add chain=forward in-interface=vlan99 src-address=10.{si}.99.0/24 action=accept comment="Local support management"']
                if level>=7:
                    c += [f'/ip firewall filter add chain=forward in-interface-list=LAN src-address=10.{si}.10.0/24 out-interface-list=SITE action=accept',f'/ip firewall filter add chain=forward in-interface-list=SITE dst-address=10.{si}.10.0/24 action=accept']
                    if 20 in vlans: c += [f'/ip firewall filter add chain=forward in-interface=vlan20 src-address=10.{si}.20.0/24 out-interface-list=SITE action=accept',f'/ip firewall filter add chain=forward in-interface-list=SITE dst-address=10.{si}.20.0/24 action=accept']
                if level>=8: c += ['/ip firewall filter add chain=forward in-interface-list=LAN out-interface-list=WAN action=accept comment="Outbound NAT traffic"']
                c += ['/ip firewall filter add chain=forward action=drop comment="Default deny routed traffic"']
            if level==10:
                peer='10.254.0.2' if si==1 else '10.254.0.1'
                c += [f'/tool netwatch add host={peer} type=simple interval=30s timeout=3s up-script={{ :log info "BRANCH VPN UP" }} down-script={{ :log warning "BRANCH VPN DOWN" }}', '# Run manually before/after changes; copy the resulting file OFF the router.', '/export file=network-config', '# RouterOS export is not a disk snapshot; private keys are omitted by default.']
            c += ['/ip address print without-paging','/ip route print without-paging','/ip dhcp-server lease print without-paging','/ip firewall filter print stats without-paging']
            configs[router['name']]='\n'.join(c)+'\n'
        siteinfo.append({'router':router,'switches':switches,'vlans':vlans})
    if level==7: connect(siteinfo[0]['router'],1,siteinfo[1]['router'],1)
    if level>=8:
        isp=node('LAB-ISP','router',370,-470)
        connect(siteinfo[0]['router'],1,isp,0);connect(siteinfo[1]['router'],1,isp,1)
        if level==8: connect(siteinfo[0]['router'],2,siteinfo[1]['router'],2)
        c=base_config('LAB-ISP')+['/ip address add address=192.0.2.1/30 interface=ether1','/ip address add address=198.51.100.1/30 interface=ether2','/interface bridge add name=loopback','/ip address add address=203.0.113.10/32 interface=loopback','# Isolated provider simulator: no NAT, no upstream and NO routes to 10.0.0.0/8.','/ip route print']
        configs['LAB-ISP']='\n'.join(c)+'\n'
        plan += [{'device':'LAB-ISP','interface':'ether1','address':'192.0.2.1/30','network':'192.0.2.0/30','vlan':None},{'device':'LAB-ISP','interface':'ether2','address':'198.51.100.1/30','network':'198.51.100.0/30','vlan':None},{'device':'LAB-ISP','interface':'loopback','address':'203.0.113.10/32','network':'203.0.113.10/32','vlan':None}]
        for si in (1,2): plan.append({'device':siteinfo[si-1]['router']['name'],'interface':'ether2','address':'192.0.2.2/30' if si==1 else '198.51.100.2/30','network':'192.0.2.0/30' if si==1 else '198.51.100.0/30','vlan':None})
    if level>=7:
        for si in (1,2): plan.append({'device':siteinfo[si-1]['router']['name'],'interface':('ether2' if level==7 else 'ether3') if level<9 else 'wg-branch','address':f'10.255.0.{si}/30' if level<9 else f'10.254.0.{si}/30','network':'10.255.0.0/30' if level<9 else '10.254.0.0/30','vlan':None})
    if level>=9:
        for si in (1,2):
            remote=2 if si==1 else 1
            peerwan='198.51.100.2' if si==1 else '192.0.2.2'
            name=siteinfo[si-1]['router']['name']
            configs[name+'-vpn-peers']='\n'.join(['# SECOND STAGE: get the OTHER router public key with:', '# /interface wireguard print detail', '# Set this global in the current console; never paste a private key.', '# :global PeerPublicKey "OTHER_ROUTER_PUBLIC_KEY"', ':global PeerPublicKey', ':if ([:len $PeerPublicKey] != 44) do={ :error "Set the other router public key first" }',f'/interface wireguard peers add interface=wg-branch public-key=$PeerPublicKey allowed-address=10.254.0.{remote}/32,10.{remote}.0.0/16 endpoint-address={peerwan} endpoint-port=51820 persistent-keepalive=25s',f'/ip route add dst-address=10.{remote}.0.0/16 gateway=wg-branch','/interface wireguard peers print detail'])+'\n'
    # Exact physical port-to-port wiring, with no unconnected filler devices.
    names={n['node_id']:n for n in nodes}
    wiring=[]
    for link in links:
        ends=[]
        for end in link['nodes']:
            n=names[end['node_id']]; p=end['adapter_number']
            ends.append(n['name']+':'+('eth0' if n['node_type']=='vpcs' else f'ether{p+1}'))
        wiring.append(' ↔ '.join(ends))
    checks += [{'task':'افحص الروابط الموصولة والأسماء وفق المخطط.','command':'show ip / show arp (VPCS); /interface print (RouterOS)','expected':'كل جهاز له رابط فعلي؛ لا عناوين مكررة.'}]
    if level<=2:
        checks += [{'task':'من HQ-ADMIN-1 اختبر HQ-ADMIN-2.','command':'ping 10.1.10.102','expected':'نجاح الاتصال داخل /24.'}]
        if level==2: checks += [{'task':'عطل مقصود على الجهاز الثالث ثم إصلاحه.','command':'ip 10.1.11.103/24\nping 10.1.10.101\nip 10.1.10.103/24\nping 10.1.10.101','expected':'يفشل الاختبار الأول ثم ينجح الثاني؛ وثّق السبب.'}]
    else:
        checks += [{'task':'بعد تطبيق إعدادات الراوتر أعد طلب DHCP على كل VPCS.','command':'ip dhcp\nshow ip','expected':'عنوان .100–.199 وشبكة وقناع وبوابة صحيحة؛ الحفظ بعد النجاح بـ save.'}, {'task':'اختبر الاتصال بين جهازين في VLAN واحدة (إن وجدا).','command':'show ip\nping <OTHER_PC_LEASE_ADDRESS>','expected':'نجاح؛ استخدم العنوان الفعلي من DHCP وليس عنوانًا مفترضًا.'}]
    if level==4: checks += [{'task':'اختبر الإدارة ← المبيعات قبل إضافة سياسات المنع.','command':'ping <SALES_PC_LEASE_ADDRESS>','expected':'ينجح عبر الراوتر؛ VLAN وحدها ليست جدارًا ناريًا.'}]
    if level>=5:
        checks += [{'task':'اختبر الإدارة ← المبيعات، ثم الدعم ← المبيعات.','command':'ping <SALES_PC_LEASE_ADDRESS>','expected':'الأول يفشل، والثاني ينجح من جهاز VLAN 99؛ افحص عدادات الجدار الناري.'},{'task':'محاولة ping عنوان إدارة السويتش من المبيعات ثم الدعم.','command':'ping 10.1.99.10','expected':'يفشل من VLAN 20 وينجح من VLAN 99.'}]
    if level>=6 and 30 in sites[0][0]: checks += [{'task':'اختبر الضيف ← جهاز داخلي أو عنوان إدارة.','command':'ping 10.1.99.10','expected':'فشل متوقع، وليس عطلًا؛ تثبت عدادات DROP سبب المنع.'}]
    if level>=7: checks += [{'task':'اختبر موظف المقر VLAN 10 ← موظف الفرع VLAN 10.','command':'ping <BRANCH_ADMIN_PC_LEASE_ADDRESS>\ntrace <BRANCH_ADMIN_PC_LEASE_ADDRESS>','expected':'نجاح في الاتجاهين بعد اكتمال التوجيه؛ فشل عبور الضيوف متوقع.'}]
    if level>=8: checks += [{'task':'من VPCS اختبر DNS وNAT إلى المزوّد الوهمي.','command':'ping training.example.test','expected':'يُحل إلى 203.0.113.10 ويستجيب. افحص /ip firewall connection print وعداد NAT؛ هذا ليس إنترنت حقيقيًا.'}]
    if level>=9: checks += [{'task':'تحقق من تشفير وصلة الفرع ثم عطّل النفق مؤقتًا.','command':'/interface wireguard peers print detail\n/interface wireguard disable wg-branch\n/interface wireguard enable wg-branch','expected':'بعد حركة ping يظهر last-handshake وrx/tx؛ عند التعطيل يفشل الاتصال ولا يوجد مسار فرع بديل غير مشفر. التقط على وصلة WAN لإثبات UDP/51820.'}]
    if level==10: checks += [{'task':'توثيق عطل النفق والنسخ الاحتياطي والاسترجاع.','command':'/tool netwatch print detail\n/log print\n/export file=network-config','expected':'سجل up/down بعد 30 ثانية؛ انسخ التصدير خارج الجهاز محليًا، ثم اختبر الاستيراد على نسخة CHR جديدة، وأعد إنشاء مفاتيح VPN.'}]
    topo={'project_id':uid(ident),'name':ident,'type':'topology','revision':9,'version':'2.2.61','auto_start':False,'auto_close':True,'auto_open':False,'scene_width':2000,'scene_height':1200,'zoom':80,'show_interface_labels':True,'topology':{'nodes':nodes,'links':links,'drawings':[],'computes':[]}}
    (folder/(ident+'.gns3')).write_text(json.dumps(topo,indent=2),encoding='utf-8')
    for name,content in configs.items():
        ext='vpc' if any(d['name']==name and d['kind']=='pc' for d in devices) else 'rsc'
        out=folder/'configs'/f'{name}.{ext}';out.parent.mkdir(exist_ok=True);out.write_text(content,encoding='utf-8')
    # Only the real GNS3 screenshot is published; no second/dark diagram image.
    address_table='\n'.join(f'| {p["device"]} | {p["interface"]} | {p["address"]} | {p["vlan"] or "—"} |' for p in plan)
    test_text='\n\n'.join(f'{i}. {t["task"]}\n```text\n{t["command"]}\n```\nالمتوقع: {t["expected"]}' for i,t in enumerate(checks,1))
    readme=f'''# {level:02d} — {title} / {en}

مختبر تدريبي بمستوى حديث تخرج، يحاكي احتياج شركة صغيرة. ليس عقد تنفيذ لشركة حقيقية ولا شهادة خبرة. لا توجد تواريخ أو نتائج نجاح مفترضة.

## الهدف والإضافة
{desc}

{delta}

## المتطلبات
- GNS3 GUI + Server 2.2.61 أو متوافق مع صيغة 9؛ QEMU x86_64 وVPCS وuBridge.
- MikroTik CHR RouterOS {VERSION}، صورة واحدة مشتركة، RAM 256 MB لكل جهاز CHR.
- شغّل `python3 prepare-image.py` لتنزيل الصورة من MikroTik إلى مجلد الصور المحلي. راجع الترخيص بنفسك؛ لا نوزع صورة RouterOS ضمن الحزمة.
- الرخصة المجانية لـ CHR محدودة إلى 1 Mbps للرفع لكل واجهة؛ مناسبة لاختبار الوظائف لا لقياس أداء شركة. راجع https://help.mikrotik.com/docs/spaces/ROS/pages/18350234/Cloud+Hosted+Router+CHR
- الأجهزة: {len(nodes)}؛ منها {sum(n['node_type']=='qemu' for n in nodes)} CHR. ذاكرة CHR الإجمالية {sum(n['node_type']=='qemu' for n in nodes)*256} MB، إضافة إلى GNS3 والنظام.
- المختبر معزول بالكامل: لا Cloud ولا NAT node يصل بجهازك أو بشبكة شركة. لا أجهزة من Cisco.

## الفتح والتطبيق لأول مرة
1. استخرج ZIP كاملًا في مجلد قابل للكتابة، ثم جهّز صورة CHR والأدوات.
2. افتح `{ident}.gns3` من File → Open في GNS3. إذا طلب QEMU path اختر الملف التنفيذي المحلي. لا يبدأ التشغيل تلقائيًا.
3. ابدأ أجهزة CHR أولًا. أول دخول من Console: المستخدم admin وكلمة المرور فارغة على الصورة النظيفة؛ ارفض عرض الترخيص التجريبي واضبط كلمة مرور محلية قوية عند طلبها. لا تصل المختبر بشبكة حقيقية أثناء التهيئة.
4. في Console لكل CHR عرّف `:global LabPassword "كلمة مرور محلية تختارها من 16 حرفًا أو أكثر"` ثم الصق محتوى ملف الجهاز من configs. لا تُنشر كلمة مرورك. الملفات مرة واحدة فقط على CHR نظيف؛ إعادة لصقها تنشئ عناصر مكررة.
5. ابدأ VPCS ثم طبق ملفه `.vpc` أو نفّذ `ip dhcp` بعد جاهزية الراوتر؛ قد يفشل DHCP الآلي إذا بدأ قبل إعداد الراوتر. استخدم `save` بعد نجاحه.
6. {'لتفعيل VPN: طبق ملفات الراوتر الأساسية، وانسخ public-key من كل راوتر إلى المتغير PeerPublicKey في الراوتر الآخر، ثم طبق ملفه *-vpn-peers.rsc. لا تتبادل private-key.' if level>=9 else 'نفّذ اختبارات القبول أدناه وسجل النتيجة الفعلية.'}
7. احتفظ بمجلد المشروع كاملًا بعد العمل: ملفات project-files تحتوي الأقراص التفاضلية وإعدادات RouterOS الفعلية. حفظ ملف .gns3 وحده لا يحفظ القرص. نسخة ZIP المرفقة هي مصدر مختبر نظيف وليست لقطة لجهاز سبق ضبطه.

## الأوامر والحماية
- CHR يعمل كسويتش برمجي في ملفات SW وكراوتر في R1 وLAB-ISP. هذا تدريب على RouterOS وليس قياس أداء سويتش عتادي.
- خدمات الإدارة الشبكية معطلة؛ التهيئة عبر Serial Console داخل GNS3. شبكة الإدارة تختبر العزل والوصول باستخدام ICMP فقط، وليست SSH server.
- في المراحل 1–4 لا توجد سياسة منع نهائية بين الأقسام. بدءًا من 5 يوجد default deny للتوجيه وللوصول إلى أجهزة الشبكة؛ حزم DHCP وDNS والاستجابات مسموحة وفق القواعد.
- الضيوف: منفذ Ethernet في VLAN، لا محاكاة راديوية أو Access Point أو شبكة Wi-Fi فعلية.
- لا خوادم أعمال أو ERP أو مبيعات مُدّعاة: الأجهزة الطرفية VPCS لاختبار IPv4 فقط، لا نظام تشغيل مستخدم كامل.
- رخصة المختبر المجانية لا تثبت أداء إنتاجيًا، وWireGuard لا يغني عن مراجعة أمنية قبل أي استخدام فعلي.

## الروابط
```text
{chr(10).join(wiring)}
```

## خطة العناوين
| الجهاز | الواجهة | العنوان | VLAN |
|---|---|---|---|
{address_table}

## اختبارات القبول — المتوقع وليس نتائج مُسجلة
{test_text}

## أدلة التعلم التي تضيفها بعد التطبيق
- لقطة حقيقية من GNS3، وshow ip وping/traceroute قبل إصلاح عطل وبعده.
- جدول: الاختبار / المتوقع / الفعلي / تاريخ التطبيق / ملاحظة.
- لا تغيّر الحالة إلى «مُختبر» إلا بعد إتمام اختبارات هذا المشروع. لقطة GNS3 ليست وحدها إثبات تشغيل.
- في مشروع 10: انسخ `/export file=network-config` خارج CHR بمساعدة المجلدات/وسيلة نقل محلية آمنة. لا تُفعّل خدمة إدارة عامة لمجرد التحميل. يمكن حفظ `/export` النصي من Console بدل نقل ملف. التصدير لا يتضمن أسرار VPN افتراضيًا؛ أنشئ مفاتيح جديدة عند الاسترجاع وأعد ربط الأقران. لا تضع backup أو كلمات مرور في الموقع العام.
'''
    digest_payload={'configs':[{'name':name,'commands':body} for name,body in configs.items()],'wiring':wiring,'addresses':plan}
    digest=hashlib.sha256(json.dumps(digest_payload,ensure_ascii=False,sort_keys=True).encode('utf-8')).hexdigest()
    candidate=VERIFICATION.get(ident)
    verified=candidate if candidate and candidate.get('sourceSha256')==digest else None
    if verified and verified.get('passed'):
        readme += f'''\n## سجل التحقق الأساسي الفعلي\n\nنجح {len(verified['checks'])} اختبارات أساسية آلية على GNS3 2.2.61 وCHR 7.20.4. التفاصيل في `verification.json` داخل هذه الحزمة. هذا السجل ليس ادعاء تنفيذ يدوي من صاحب المعرض، ولا يحدد زمن اكتساب المهارة. لا يساوي اختبار قبول شاملًا أو تدقيقًا أمنيًا؛ لم تثبت استعادة النسخ الاحتياطي أو تحليل حزم WAN أو اعتماد الأداء أو Wi-Fi أو عتاد فعلي.\n'''
    kinds={d['name']:d['kind'] for d in devices}
    guides=[build_guide(name,body,kinds.get(name,'router')) for name,body in configs.items()]
    guides.sort(key=lambda g:({'router':0,'switch':1,'pc':2}.get(g['kind'],3),g['name']))
    (folder/'commands-guide.txt').write_text(render_text(title,guides),encoding='utf-8')
    readme += '''\n## دليل الأوامر المشروح\n\nافتح [commands-guide.txt](commands-guide.txt) لقراءة الأوامر بعناوين مثل Security وSwitch/Bridge وVLAN وDHCP وRouting، مع وظيفة كل أمر ومطالبة الجهاز الأصلية. الدليل للقراءة، لا للصق: ملفات `configs/*.rsc` و`configs/*.vpc` و`commands.txt` تبقى إعدادات نظيفة بلا مطالبة الطرفية. أمثلة Clock وExport وReboot في المرجع اختيارية وليست إضافة واجبة لإعدادات المختبر.\n'''
    (folder/'README.md').write_text(readme,encoding='utf-8')
    command_text='\n\n'.join(f'===== {name} =====\n{content}' for name,content in configs.items())
    (folder/'commands.txt').write_text(command_text,encoding='utf-8')
    (folder/'acceptance-tests.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
    prepare=(SITE/'tools/prepare-network-image.py').read_text(encoding='utf-8')
    (folder/'prepare-image.py').write_text(prepare,encoding='utf-8')
    proof=verified
    record=proof or {'passed':False,'scope':'runtime-unverified','reason':'No matching runtime record for the current configuration, wiring and addresses.'}
    (folder/'verification.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
    entry={'id':ident,'number':level,'title':title,'en':en,'description':desc,'skills':skills.split(' • '),'delta':delta,'count':len(nodes),'chrCount':sum(n['node_type']=='qemu' for n in nodes),'devices':devices,'configs':[{'name':name,'commands':body} for name,body in configs.items()],'tests':checks,'addresses':plan,'wiring':wiring,'status':'basic-runtime-checks-passed' if proof and proof.get('passed') else 'source-ready-runtime-unverified','verification':proof,'sourceSha256':digest,'assetPath':'assets/network-'+ident,'commandGuides':guides,'commandReference':REFERENCE,'commandNotes':REFERENCE_NOTES}
    MANIFEST.append(entry)
    with zipfile.ZipFile(ROOT/(ident+'.zip'),'w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(folder.rglob('*')):
            if p.is_file(): z.write(p,arcname=ident+'/'+str(p.relative_to(folder)))


def remove_legacy_section(source):
    """The preserved fundamentals are source assets only, not portfolio cards."""
    start='      <!-- NETWORK PROJECTS START (generated cards) -->'
    end='      <!-- NETWORK PROJECTS END -->'
    if start in source:
        a=source.index(start);b=source.index(end,a)+len(end)
        source=source[:a]+source[b:]
    return source.replace('<script src="network-data.js"></script>\n','')


def main(render_legacy=False):
    ROOT.mkdir(parents=True,exist_ok=True)
    for n,s in enumerate(SPECS,1): generate(n,s)
    (ROOT/'manifest.json').write_text(json.dumps(MANIFEST,ensure_ascii=False,indent=2),encoding='utf-8')
    (SITE/'network-data.js').write_text('// Generated by tools/build-network-projects.py; no credentials.\nwindow.NETWORK_PROJECTS = '+json.dumps(MANIFEST,ensure_ascii=False)+';\n',encoding='utf-8')
    if not render_legacy:
        index=SITE/'index.html';index.write_text(remove_legacy_section(index.read_text(encoding='utf-8')),encoding='utf-8')
        print('Generated',len(MANIFEST),'preserved source projects; legacy cards remain removed.')
        return
    cards=[]
    for p in MANIFEST:
        path=p['assetPath']
        tags=''.join(f'<span class="tag" dir="ltr">{esc(t)}</span>' for t in p['skills'])
        diagram='<p class="network-image-note">لقطة التطبيق غير متاحة لهذه النسخة.</p>'
        if (SITE/path/'shot1.png').exists():
            shots=esc(json.dumps([{'src':path+'/shot1.png','alt':'لقطة حقيقية من GNS3 — '+p['title']+' — فتح المخطط لا يثبت اجتياز الاختبارات'}],ensure_ascii=False))
            diagram=f'''<div class="card-slider network-gallery"><button type="button" class="card-slider-btn card-slider-prev" aria-label="الصورة السابقة" hidden>❯</button><img src="{path}/shot1.png" alt="لقطة حقيقية من GNS3 — {esc(p['title'])}" class="card-slider-img" loading="lazy" data-shots='{shots}' width="1360" height="900"><button type="button" class="card-slider-btn card-slider-next" aria-label="الصورة التالية" hidden>❮</button><div class="card-slider-counter" dir="ltr" hidden>1 / 1</div></div><p class="network-image-note">لقطة من GNS3. انقر للتكبير؛ الصورة وحدها ليست دليل نجاح.</p><div class="network-media-links"><a class="link" href="{path}/shot1.png" target="_blank" rel="noopener">فتح لقطة البرنامج</a></div>'''
        state='اختبارات أساسية ناجحة · ليست اعتمادًا إنتاجيًا' if p['status']=='basic-runtime-checks-passed' else 'مختبر تدريبي · لم يُختبر تشغيله بعد'
        cards.append(f'''      <article class="card network-card" lang="ar" dir="rtl" id="network-{p['number']:02d}" aria-labelledby="network-title-{p['number']}">
        <div class="top"><div class="icon network-step" aria-hidden="true">{p['number']:02d}</div><div><h3 id="network-title-{p['number']}">{esc(p['title'])}</h3><div class="sub" lang="en" dir="ltr">{esc(p['en'])}</div></div></div>
        <p>{esc(p['description'])}</p>
        {diagram}
        <div class="network-meta"><span>{p['count']} أجهزة</span><span>{state}</span></div>
        <p class="network-delta"><strong>الإضافة في هذه المرحلة:</strong> {esc(p['delta'])}</p>
        <div class="tags">{tags}</div>
        <div class="network-actions"><a class="btn btn-p" href="{path}/commands-guide.txt" data-network-open="{p['id']}">الشرح والأوامر</a><a class="btn btn-o" href="assets/network-projects/{p['id']}.zip" download>تحميل مشروع GNS3</a></div>
        <a class="link" href="{path}/README.md" target="_blank" rel="noopener">دليل التطبيق ومتطلبات التشغيل ←</a>
      </article>''')
    block='''      <!-- NETWORK PROJECTS START (generated cards) -->
      <div class="subgroup" id="network-projects" lang="ar" dir="rtl">
        <h3>🌐 مشاريع الشبكات — من الأساسيات إلى التطبيق</h3><span class="cnt">10 مختبرات متدرجة</span><div class="line"></div>
      </div>
      <aside class="project-note network-intro" lang="ar" dir="rtl">
        <strong>مسار تعلّم لحديث تخرّج، وليس ادعاء خبرة متقدمة</strong>
        <p>كل مرحلة تضيف احتياجًا عمليًا ومهارة جديدة: توصيل، عناوين، خدمات، فصل أقسام، حماية، ثم ربط فرع. سيناريوهات افتراضية لشركات صغيرة، وليست مشاريع منفّذة لشركة ركن أو عملاء فعليين، ولا تُنسب إلى فترة زمنية لم تُوثّق.</p>
        <p><b>MikroTik CHR / RouterOS 7 + VPCS فقط — دون أي أجهزة Cisco.</b> السويتشات CHR بميزة Bridge. لكل مشروع لقطة واحدة من GNS3، وحُذفت الصورة التوضيحية الداكنة الثانية؛ الصورة وحدها لا تثبت نجاح الشبكة. حالة الاختبارات الأساسية لكل مختبر مذكورة على بطاقته، ولا تعني اجتياز اختبار قبول شامل أو اعتمادًا أمنيًا.</p>
        <p>ابدأ بالمشروع 01، ولا تنتقل حتى تتمكن من شرح النتيجة وإصلاح عطل بسيط. داخل زر الأوامر ستجد إعدادات كل جهاز، وخطة العناوين، واختبارات السماح والمنع. الحزمة تحتاج GNS3 وQEMU وVPCS وصورة CHR الرسمية (الرخصة المجانية 1 Mbps، لاختبار الوظائف فقط).</p>
        <p><a class="link" href="#network-01">01–03 · الأساسيات</a> — <a class="link" href="#network-04">04–06 · التنظيم والحماية</a> — <a class="link" href="#network-07">07–10 · تطبيق على مقر وفرع</a></p>
        <p class="network-language-note">هذا القسم موثّق بالعربية؛ أسماء التقنيات والأجهزة بالإنجليزية. المختبرات معدّة للتطبيق الذاتي؛ سجل الاختبار التقني لا يوثّق زمن اكتساب المهارة أو تنفيذًا لعميل.</p>
      </aside>
'''+ '\n'.join(cards)+ '\n      <!-- NETWORK PROJECTS END -->\n'
    index=SITE/'index.html';source=index.read_text(encoding='utf-8')
    start='      <!-- NETWORK PROJECTS START (generated cards) -->'
    end='      <!-- NETWORK PROJECTS END -->\n'
    if start in source:
        a=source.index(start);b=source.index(end,a)+len(end);source=source[:a]+block+source[b:]
    else:
        marker='      <div class="subgroup reveal">\n        <h3 data-i18n="grp_personal">'
        source=source.replace(marker,block+'\n'+marker,1)
    index.write_text(source,encoding='utf-8')
    print('Generated',len(MANIFEST),'projects:',', '.join(str(p['count']) for p in MANIFEST),'devices')

if __name__=='__main__':main()
