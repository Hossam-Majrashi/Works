#!/usr/bin/env python3
"""Build GNS3/MikroTik CHR/VPCS reconstructions of the user's 8 Packet Tracer projects,
keeping the existing e13-campus-ospf project intact, and update site data & index.html.
"""
from pathlib import Path
import csv
import hashlib
import html
import importlib.util
import json
import shutil
import uuid
import zipfile

from network_documents import blocks as document_blocks
from network_command_guide import REFERENCE, REFERENCE_NOTES, build_guide, render_text

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE / 'assets/enterprise-networks'
IMAGE = 'chr-7.20.4.img'

_base_spec = importlib.util.spec_from_file_location('base_mod', SITE / 'tools/build-network-projects.py')
_base = importlib.util.module_from_spec(_base_spec)
_base_spec.loader.exec_module(_base)
base_config = _base.base_config


def uid(value):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'hossam-pt-to-gns3/v1/' + value))


def esc(value):
    return html.escape(str(value), quote=True)


def save_text(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')


def save_json(path, value):
    save_text(path, json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def mac_for(ident, index):
    raw = uuid.UUID(uid(ident + '/mac/' + str(index))).hex
    return '02:' + ':'.join(raw[i:i + 2] for i in range(0, 10, 2))


def make_builder(ident):
    nodes = []
    links = []
    drawings = []
    configs = {}
    devices = []
    addresses = []
    wiring = []
    qemu_idx = [0]

    def add_node(name, kind, x, y, adapters=1, role=None, label_text=None):
        pc = kind in ('pc', 'printer', 'phone', 'vpcs-server')
        if pc:
            sym = {
                'printer': ':/symbols/affinity/circle/blue/printer.svg',
                'phone': ':/symbols/affinity/circle/blue/ip_phone.svg',
                'vpcs-server': ':/symbols/server.svg',
            }.get(kind, ':/symbols/vpcs_guest.svg')
            props = {'startup_script': ''}
            dev_kind = 'pc'
            ext = 'vpc'
        else:
            qemu_idx[0] += 1
            sym = {
                'switch': ':/symbols/ethernet_switch.svg',
                'server': ':/symbols/server.svg',
            }.get(kind, ':/symbols/router.svg')
            props = {
                'qemu_path': 'qemu-system-x86_64',
                'hda_disk_image': IMAGE,
                'hda_disk_interface': 'virtio',
                'ram': 256,
                'cpus': 1,
                'adapters': adapters,
                'adapter_type': 'virtio-net-pci',
                'platform': 'x86_64',
                'linked_clone': True,
                'boot_priority': 'c',
                'options': '',
                'process_priority': 'normal',
                'mac_address': mac_for(ident, qemu_idx[0]),
                'on_close': 'power_off',
                'usage': 'Fresh CHR / RouterOS 7.20.4. Apply configs/<name>.rsc once through Console.',
            }
            dev_kind = 'switch' if kind == 'switch' else 'router'
            ext = 'rsc'
        n = {
            'node_id': uid(f'{ident}/node/{name}'),
            'name': name,
            'node_type': 'vpcs' if pc else 'qemu',
            'compute_id': 'local',
            'console_type': 'telnet',
            'console_auto_start': False,
            'x': int(x),
            'y': int(y),
            'z': 1,
            'symbol': sym,
            'port_name_format': 'eth{port0}' if pc else 'ether{port1}',
            'label': {
                'text': label_text or name,
                'x': -32,
                'y': -52 if (label_text and '\n' in label_text) else -30,
                'rotation': 0,
                'style': 'font-family: TypeWriter;font-size: 13.0;font-weight: bold;fill: #17233d;fill-opacity: 1.0;',
            },
            'properties': props,
        }
        nodes.append(n)
        devices.append({'name': name, 'kind': dev_kind, 'file': f'configs/{name}.{ext}', 'role': role or kind})
        return n

    byname = {}

    def node(name, kind, x, y, adapters=1, role=None, label_text=None):
        n = add_node(name, kind, x, y, adapters, role, label_text)
        byname[name] = n
        return n

    def connect(a_name, a_port_1based, b_name, b_port_1based, desc=''):
        a = byname[a_name]
        b = byname[b_name]
        links.append({
            'link_id': uid(f'{ident}/link/{a_name}/{a_port_1based}/{b_name}/{b_port_1based}'),
            'nodes': [
                {'node_id': a['node_id'], 'adapter_number': a_port_1based - 1, 'port_number': 0},
                {'node_id': b['node_id'], 'adapter_number': b_port_1based - 1, 'port_number': 0},
            ],
        })
        pa = f'eth{a_port_1based - 1}' if a['node_type'] == 'vpcs' else f'ether{a_port_1based}'
        pb = f'eth{b_port_1based - 1}' if b['node_type'] == 'vpcs' else f'ether{b_port_1based}'
        wiring.append(f'{a_name} {pa} <-> {b_name} {pb}' + (f' | {desc}' if desc else ''))

    def drawing(key, x, y, width, height, inner):
        drawings.append({
            'drawing_id': uid(f'{ident}/drawing/{key}'),
            'x': int(x),
            'y': int(y),
            'z': -2,
            'rotation': 0,
            'svg': f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">{inner}</svg>',
        })

    def set_vpcs(name, ip=None, prefix=24, gw=None, dhcp=False):
        lines = [f'set pcname {name}']
        if dhcp:
            lines.append('ip dhcp')
        elif ip:
            lines.append(f'ip {ip}/{prefix}' + (f' {gw}' if gw else ''))
        lines.append('save')
        cmd = '\n'.join(lines) + '\n'
        configs[name] = cmd
        byname[name]['properties']['startup_script'] = cmd

    def addr(dev, iface, ip, vlan=None):
        addresses.append({'device': dev, 'interface': iface, 'address': ip, 'vlan': vlan})

    return {
        'node': node,
        'connect': connect,
        'drawing': drawing,
        'set_vpcs': set_vpcs,
        'addr': addr,
        'nodes': nodes,
        'links': links,
        'drawings': drawings,
        'configs': configs,
        'devices': devices,
        'addresses': addresses,
        'wiring': wiring,
        'byname': byname,
    }


def switch_plain_rsc(name, active_ports, total_ports=26):
    c = base_config(name) + [
        '/system note set show-at-login=yes note="Unauthorized Access Prohibited"',
        '/ip settings set ip-forward=no',
        '/interface bridge add name=br-lab protocol-mode=rstp vlan-filtering=no',
    ]
    for p in active_ports:
        c.append(f'/interface bridge port add bridge=br-lab interface=ether{p} edge=yes')
    for p in range(1, total_ports + 1):
        if p not in active_ports:
            c.append(f'/interface ethernet set ether{p} disabled=yes')
    c += ['/interface bridge port print detail without-paging']
    return '\n'.join(c) + '\n'


def switch_vlan_rsc(name, trunk_port, access_groups, total_ports=26):
    """access_groups: list of (vlan_id, [ports])"""
    c = base_config(name) + [
        '/system note set show-at-login=yes note="Unauthorized Access Prohibited"',
        '/ip settings set ip-forward=no',
        '/interface bridge add name=br-lab protocol-mode=rstp vlan-filtering=no',
    ]
    active = set()
    if trunk_port is not None:
        active.add(trunk_port)
        c.append(f'/interface bridge port add bridge=br-lab interface=ether{trunk_port} frame-types=admit-only-vlan-tagged ingress-filtering=yes')
    for vid, ports in access_groups:
        for p in ports:
            active.add(p)
            c.append(f'/interface bridge port add bridge=br-lab interface=ether{p} pvid={vid} frame-types=admit-only-untagged-and-priority-tagged ingress-filtering=yes edge=yes bpdu-guard=yes')
    for vid, ports in access_groups:
        untagged = ','.join(f'ether{p}' for p in ports)
        tagged_part = f' tagged=ether{trunk_port}' if trunk_port is not None else ''
        c.append(f'/interface bridge vlan add bridge=br-lab vlan-ids={vid}{tagged_part} untagged={untagged}')
    c.append('/interface bridge set br-lab vlan-filtering=yes')
    for p in range(1, total_ports + 1):
        if p not in active:
            c.append(f'/interface ethernet set ether{p} disabled=yes')
    c += ['/interface bridge port print detail without-paging', '/interface bridge vlan print detail without-paging']
    return '\n'.join(c) + '\n'


# ---------------------------------------------------------------------------
# 8 Project Builders matching /home/hossam/Desktop/Cisco Packet Tracer/Project
# ---------------------------------------------------------------------------

def build_e01_office_dhcp():
    ident = 'e01-office-dhcp'
    b = make_builder(ident)
    b['node']('R1', 'router', 0, -240, 2)
    b['node']('SW1', 'switch', 0, -20, 26)
    b['connect']('R1', 1, 'SW1', 25, 'LAN gateway 192.168.1.1/24')
    b['addr']('R1', 'ether1', '192.168.1.1/24')

    for i in range(1, 7):
        pc = f'PC{i}'
        b['node'](pc, 'pc', -390 + (i - 1) * 130, 220, 1, label_text=f'{pc}\nDHCP')
        b['connect']('SW1', i, pc, 1, 'DHCP client')
        b['set_vpcs'](pc, dhcp=True)
        b['addr'](pc, 'eth0', 'DHCP (192.168.1.11-254)')

    b['node']('Printer1', 'printer', 390, 220, 1, role='printer', label_text='Printer1\n192.168.1.5/24')
    b['connect']('SW1', 7, 'Printer1', 1, 'Static printer (excluded .1-.10)')
    b['set_vpcs']('Printer1', ip='192.168.1.5', prefix=24, gw='192.168.1.1')
    b['addr']('Printer1', 'eth0', '192.168.1.5/24')

    r1 = base_config('R1') + [
        '/system note set show-at-login=yes note="Unauthorized Access Prohibited"',
        '/ip settings set ip-forward=yes',
        '/ip address add address=192.168.1.1/24 interface=ether1',
        '/ip pool add name=MY_POOL ranges=192.168.1.11-192.168.1.254',
        '/ip dhcp-server add name=dhcp1 interface=ether1 address-pool=MY_POOL lease-time=8h disabled=no',
        '/ip dhcp-server network add address=192.168.1.0/24 gateway=192.168.1.1 dns-server=8.8.8.8',
        '/ip firewall filter add chain=input connection-state=established,related action=accept',
        '/ip firewall filter add chain=input connection-state=invalid action=drop',
        '/ip firewall filter add chain=input in-interface=ether1 protocol=udp dst-port=67 action=accept comment="DHCP"',
        '/ip firewall filter add chain=input in-interface=ether1 protocol=icmp action=accept comment="Lab ping"',
        '/ip firewall filter add chain=input action=drop comment="Console only"',
        '/ip dhcp-server lease print without-paging',
    ]
    b['configs']['R1'] = '\n'.join(r1) + '\n'
    b['configs']['SW1'] = switch_plain_rsc('SW1', [1, 2, 3, 4, 5, 6, 7, 25])

    b['drawing']('title', -520, -370, 1040, 80, '<text x="520" y="34" text-anchor="middle" font-family="sans-serif" font-size="24" font-weight="bold" fill="#17233d">01 | Office LAN — Router DHCP &amp; Static Printer</text><text x="520" y="62" text-anchor="middle" font-family="sans-serif" font-size="16" fill="#334155">192.168.1.0/24 | Pool .11-.254 | Excluded .1-.10 (Printer .5)</text>')
    b['drawing']('lan', -470, 110, 960, 220, '<rect x="0" y="0" width="960" height="220" rx="18" fill="#dbeafe" fill-opacity="0.55" stroke="#64748b" stroke-width="2"/><text x="20" y="28" font-family="sans-serif" font-size="16" font-weight="bold" fill="#1e293b">Office LAN 192.168.1.0/24 (6 DHCP PCs + Static Printer 192.168.1.5)</text>')

    return {
        'id': ident, 'number': 1, 'count': 9, 'chrCount': 2,
        'ptSource': '1/first project.pkt + 1/command.txt',
        'title': 'شبكة مكتب وخدمة DHCP وطابعة ثابتة',
        'en': 'Office LAN with Router DHCP & Static Printer',
        'businessAr': 'مشروع Packet Tracer منقول إلى GNS3 — توزيع عناوين تلقائي وحجز الطابعة',
        'description': 'راوتر R1 يوزع العناوين عبر DHCP لنطاق 192.168.1.0/24 مع استثناء 192.168.1.1–192.168.1.10 لحفظ عنوان الطابعة الثابت 192.168.1.5 وستة حواسيب متصلة بسويتش.',
        'delta': 'نقل مشروع Packet Tracer الأول إلى GNS3 باستخدام MikroTik CHR وVPCS مع فصل مجال DHCP عن العناوين الثابتة.',
        'skills': ['GNS3', 'RouterOS 7', 'VPCS', 'DHCP Server', 'Excluded Range'],
        'hasDhcp': True, 'hasAcl': False, 'hasRouter': True,
        'departments': [{'ar': 'الشبكة المحلية للمكتب', 'site': 'Office', 'vlan': 1, 'devices': ['PC1..PC6', 'Printer1']}],
        'workOrders': ['تهيئة R1 كبوابة 192.168.1.1 وخادم DHCP للنطاق .11–.254.', 'ضبط Printer1 بعنوان ثابت 192.168.1.5 خارج نطاق التوزيع.', 'التحقق من حصول PC1–PC6 على عناوين عبر DHCP ونجاح Ping إلى الطابعة والبوابة.'],
        'incident': 'إذا حصل جهاز على عنوان APIPA أو تكرر عنوان الطابعة، افحص مجال DHCP واستثناء .1–.10.',
        'policies': [{'site': 'Office', 'source': 'PC1..PC6', 'destination': 'Printer1 (192.168.1.5)', 'protocol': 'IPv4/ICMP', 'ports': 'any', 'ingress': 'ether1-6', 'egress': 'ether7', 'decision': 'ALLOW', 'reason': 'نفس الشبكة المحلية 192.168.1.0/24 دون عزل.'}],
        'tests': [
            {'task': 'فحص عنوان البوابة وخادم DHCP على R1', 'command': '/ip address print without-paging\n/ip dhcp-server lease print without-paging', 'expected': 'ظهور 192.168.1.1/24 على ether1 وتوزيع عناوين من 192.168.1.11 فصاعدًا.'},
            {'task': 'طلب DHCP على الحواسيب وفحص الطابعة', 'command': 'ip dhcp\nshow ip\nping 192.168.1.5 -c 3\nping 192.168.1.1 -c 3', 'expected': 'استلام عنوان ضمن .11–.254 ونجاح Ping إلى الطابعة 192.168.1.5 والبوابة 192.168.1.1.'},
        ],
        'mappingNotes': [
            'في Packet Tracer استخدم المشروع Router 1941 وSwitch 2960 و6 PCs وPrinter؛ في GNS3 نُفّذت بـ CHR للراوتر والسويتش وVPCS للحواسيب والطابعة.',
            'أمر Cisco `ip dhcp excluded-address 192.168.1.1 192.168.1.10` يقابله في RouterOS تحديد `ranges=192.168.1.11-192.168.1.254` في `/ip pool`.',
            'تم الحفاظ على منافذ التوصيل: Gi0/0 للراوتر يقابل ether1، ومنفذ السويتش Gi0/1 يقابل ether25، ومنافذ الحواسيب والطابعة على ether1–ether7.',
        ],
        'packetWalk': '# مسار الحزمة من PC1 إلى Printer1\n\n- يطلب PC1 عنوانًا عبر DHCP Broadcast (UDP 67/68) عبر SW1 ليصل إلى R1.\n- يمنحه R1 عنوانًا ضمن MY_POOL (مثل 192.168.1.254 أو 192.168.1.11) وبوابة 192.168.1.1.\n- عند Ping إلى 192.168.1.5 يرسل PC1 طلب ARP داخل الشبكة نفسها عبر SW1 ويستجيب Printer1 مباشرة عبر Layer 2.',
        'builder': b, 'scene': (1400, 1000),
    }


def build_e02_vlan_isolation():
    ident = 'e02-vlan-isolation'
    b = make_builder(ident)
    b['node']('SW1', 'switch', 0, -40, 26)
    pcs = [
        ('PC1', 1, 10, '192.168.10.10', '192.168.10.1', -270, 200),
        ('PC2', 2, 10, '192.168.10.11', '192.168.10.1', -100, 200),
        ('PC4', 3, 20, '192.168.20.11', '192.168.20.1', 100, 200),
        ('PC3', 4, 20, '192.168.20.10', '192.168.20.1', 270, 200),
    ]
    for name, port, vlan, ip, gw, x, y in pcs:
        b['node'](name, 'pc', x, y, 1, label_text=f'{name}\n{ip}/24')
        b['connect']('SW1', port, name, 1, f'Access VLAN {vlan}')
        b['set_vpcs'](name, ip=ip, prefix=24, gw=gw)
        b['addr'](name, 'eth0', f'{ip}/24', vlan)

    b['configs']['SW1'] = switch_vlan_rsc('SW1', None, [(10, [1, 2]), (20, [3, 4])])
    b['drawing']('title', -430, -230, 860, 80, '<text x="430" y="34" text-anchor="middle" font-family="sans-serif" font-size="24" font-weight="bold" fill="#17233d">02 | L2 VLAN Isolation — Students &amp; Admin</text><text x="430" y="62" text-anchor="middle" font-family="sans-serif" font-size="16" fill="#334155">Switch only (ip-forward=no) | VLAN 10 Students vs VLAN 20 Admin</text>')
    b['drawing']('v10', -360, 110, 350, 190, '<rect x="0" y="0" width="350" height="190" rx="16" fill="#dbeafe" fill-opacity="0.6" stroke="#3b82f6" stroke-width="2"/><text x="175" y="28" text-anchor="middle" font-family="sans-serif" font-size="16" font-weight="bold" fill="#1e3a8a">Students | VLAN 10 (192.168.10.0/24)</text>')
    b['drawing']('v20', 20, 110, 350, 190, '<rect x="0" y="0" width="350" height="190" rx="16" fill="#d1fae5" fill-opacity="0.6" stroke="#10b981" stroke-width="2"/><text x="175" y="28" text-anchor="middle" font-family="sans-serif" font-size="16" font-weight="bold" fill="#065f46">Admin | VLAN 20 (192.168.20.0/24)</text>')

    return {
        'id': ident, 'number': 2, 'count': 5, 'chrCount': 1,
        'ptSource': '3/Students-Admin-vlan10-vlan20.pkt + 3/commands.txt',
        'title': 'عزل شبكات الطلاب والإدارة — Layer 2 VLANs',
        'en': 'Layer 2 VLAN Isolation (Students & Admin)',
        'businessAr': 'مشروع Packet Tracer منقول إلى GNS3 — فصل نطاقَي البث على سويتش الطبقة الثانية',
        'description': 'سويتش طبقة ثانية مع أربعة حواسيب مقسمة إلى VLAN 10 (الطلاب) وVLAN 20 (الإدارة) دون راوتر؛ يتواصل أجهزة كل قسم داخليًا ويفشل الاتصال بين القسمين.',
        'delta': 'نقل مختبر عزل VLANs من Packet Tracer إلى GNS3 عبر Bridge VLAN Filtering مع تعطيل التوجيه على السويتش.',
        'skills': ['GNS3', 'RouterOS 7', 'VPCS', '802.1Q', 'VLAN Isolation'],
        'hasDhcp': False, 'hasAcl': False, 'hasRouter': False,
        'departments': [
            {'ar': 'قسم الطلاب', 'site': 'Switch', 'vlan': 10, 'devices': ['PC1', 'PC2']},
            {'ar': 'قسم الإدارة', 'site': 'Switch', 'vlan': 20, 'devices': ['PC3', 'PC4']},
        ],
        'workOrders': ['إنشاء Bridge مع vlan-filtering=yes على SW1.', 'تخصيص ether1–2 لـ VLAN 10 وether3–4 لـ VLAN 20.', 'إثبات نجاح الاتصال داخل كل VLAN وفشله بين VLAN 10 وVLAN 20.'],
        'incident': 'إذا نجح Ping بين VLAN 10 وVLAN 20، تحقق من تفعيل vlan-filtering=yes على Bridge أو وجود عنوان خطأ.',
        'policies': [
            {'site': 'Switch', 'source': 'VLAN10 (Students)', 'destination': 'VLAN10 (Students)', 'protocol': 'L2/IPv4', 'ports': 'any', 'ingress': 'ether1-2', 'egress': 'ether1-2', 'decision': 'ALLOW', 'reason': 'نفس نطاق البث VLAN 10.'},
            {'site': 'Switch', 'source': 'VLAN10 (Students)', 'destination': 'VLAN20 (Admin)', 'protocol': 'L2/IPv4', 'ports': 'any', 'ingress': 'ether1-2', 'egress': 'ether3-4', 'decision': 'DENY', 'reason': 'شبكتان منفصلتان في الطبقة الثانية دون راوتر.'},
        ],
        'tests': [
            {'task': 'التحقق من جدول Bridge VLAN على SW1', 'command': '/interface bridge vlan print detail without-paging', 'expected': 'ether1,ether2 غير موسومتين في VLAN 10؛ ether3,ether4 غير موسومتين في VLAN 20.'},
            {'task': 'نجاح الاتصال داخل كل قسم وفشله بين القسمين', 'command': 'ping 192.168.10.11 -c 3\nping 192.168.20.10 -c 3', 'expected': 'من PC1: ينجح إلى PC2 (192.168.10.11) ويفشل إلى PC3 (192.168.20.10).'},
        ],
        'mappingNotes': [
            'أوامر Cisco `vlan 10` و`switchport access vlan 10` تقابلها في RouterOS إضافة منافذ Bridge بـ `pvid=10` وجدول `/interface bridge vlan` وتفعيل `vlan-filtering=yes`.',
            'تم تثبيت `ip-forward=no` لضمان عمل السويتش في الطبقة الثانية فقط كما في Switch 2960.',
        ],
        'packetWalk': '# مسار الإطار داخل السويتش\n\n- يرسل PC1 إلى PC2 عبر ether1: يوسم SW1 الإطار داخليًا بـ VLAN 10 ويمرره إلى ether2 دون وسم.\n- عند محاولة PC1 إرسال حزمة إلى 192.168.20.10، يبحث عن البوابة 192.168.10.1 عبر ARP فلا يرد أحد لعدم وجود راوتر، فيبقى القسمان معزولين.',
        'builder': b, 'scene': (1100, 750),
    }


def build_e03_intervlan_sales_hr():
    ident = 'e03-intervlan-sales-hr'
    b = make_builder(ident)
    b['node']('R1', 'router', 280, -20, 2)
    b['node']('SW1', 'switch', 0, -20, 26)
    b['connect']('R1', 1, 'SW1', 15, '802.1Q trunk VLAN 10,20')
    b['addr']('R1', 'vlan10', '192.168.10.1/24', 10)
    b['addr']('R1', 'vlan20', '192.168.20.1/24', 20)

    hosts = [
        ('PC1', 'pc', 1, 10, '192.168.10.11', '192.168.10.1', -420, -210),
        ('PC2', 'pc', 2, 10, '192.168.10.3', '192.168.10.1', -260, -210),
        ('PC3', 'pc', 3, 10, '192.168.10.4', '192.168.10.1', -420, -60),
        ('PC4', 'pc', 4, 10, '192.168.10.2', '192.168.10.1', -260, -60),
        ('Printer-Sales', 'printer', 5, 10, '192.168.10.5', '192.168.10.1', -120, -135),
        ('PC5', 'pc', 6, 20, '192.168.20.2', '192.168.20.1', -420, 120),
        ('PC6', 'pc', 7, 20, '192.168.20.3', '192.168.20.1', -260, 120),
        ('PC7', 'pc', 8, 20, '192.168.20.11', '192.168.20.1', -420, 270),
        ('PC8', 'pc', 9, 20, '192.168.20.4', '192.168.20.1', -260, 270),
        ('Printer-HR', 'printer', 10, 20, '192.168.20.5', '192.168.20.1', -120, 195),
    ]
    for name, kind, port, vlan, ip, gw, x, y in hosts:
        b['node'](name, kind, x, y, 1, role=kind, label_text=f'{name}\n{ip}/24')
        b['connect']('SW1', port, name, 1, f'Access VLAN {vlan}')
        b['set_vpcs'](name, ip=ip, prefix=24, gw=gw)
        b['addr'](name, 'eth0', f'{ip}/24', vlan)

    r1 = base_config('R1') + [
        '/system note set show-at-login=yes note="Unauthorized Access Prohibited"',
        '/ip settings set ip-forward=yes',
        '/interface vlan add name=vlan10 interface=ether1 vlan-id=10',
        '/interface vlan add name=vlan20 interface=ether1 vlan-id=20',
        '/ip address add address=192.168.10.1/24 interface=vlan10',
        '/ip address add address=192.168.20.1/24 interface=vlan20',
        '/ip firewall filter add chain=input connection-state=established,related action=accept',
        '/ip firewall filter add chain=input connection-state=invalid action=drop',
        '/ip firewall filter add chain=input protocol=icmp src-address=192.168.0.0/16 action=accept',
        '/ip firewall filter add chain=input action=drop',
        '/ip route print detail without-paging',
    ]
    b['configs']['R1'] = '\n'.join(r1) + '\n'
    b['configs']['SW1'] = switch_vlan_rsc('SW1', 15, [(10, [1, 2, 3, 4, 5]), (20, [6, 7, 8, 9, 10])])

    b['drawing']('title', -500, -370, 920, 80, '<text x="460" y="34" text-anchor="middle" font-family="sans-serif" font-size="24" font-weight="bold" fill="#17233d">03 | Inter-VLAN Routing (Sales &amp; HR) — Router-on-a-Stick</text><text x="460" y="62" text-anchor="middle" font-family="sans-serif" font-size="16" fill="#334155">Trunk SW1 ether15 &lt;-&gt; R1 ether1 | VLAN 10 Sales (.10.0/24) | VLAN 20 HR (.20.0/24)</text>')
    b['drawing']('sales', -490, -280, 440, 290, '<rect x="0" y="0" width="440" height="290" rx="16" fill="#dbeafe" fill-opacity="0.55" stroke="#3b82f6" stroke-width="2"/><text x="20" y="28" font-family="sans-serif" font-size="16" font-weight="bold" fill="#1e3a8a">Sales | VLAN 10 | 192.168.10.0/24 | GW .10.1</text>')
    b['drawing']('hr', -490, 45, 440, 295, '<rect x="0" y="0" width="440" height="295" rx="16" fill="#d1fae5" fill-opacity="0.55" stroke="#10b981" stroke-width="2"/><text x="20" y="28" font-family="sans-serif" font-size="16" font-weight="bold" fill="#065f46">HR | VLAN 20 | 192.168.20.0/24 | GW .20.1</text>')

    return {
        'id': ident, 'number': 3, 'count': 12, 'chrCount': 2,
        'ptSource': 'شرح2/Project 2.pkt + شرح2/VLAN.txt',
        'title': 'ربط أقسام المبيعات والموارد البشرية — Router-on-a-Stick',
        'en': 'Inter-VLAN Routing: Sales & HR (Router-on-a-Stick)',
        'businessAr': 'مشروع Packet Tracer منقول إلى GNS3 — توجيه بين VLANs عبر وصلة Trunk',
        'description': 'راوتر وسويتش وعشرة أجهزة طرفية (ثمانية حواسيب وطابعتان) موزعة بين VLAN 10 (المبيعات) وVLAN 20 (الموارد البشرية)، مع توجيه Inter-VLAN عبر وصلة Trunk على ether15.',
        'delta': 'ترقية عزل VLANs إلى توجيه Router-on-a-Stick عبر واجهات VLAN فرعية على راوتر CHR، مع الحفاظ على رقم منفذ الـTrunk (ether15 = fa0/15).',
        'skills': ['GNS3', 'RouterOS 7', 'VPCS', '802.1Q Trunk', 'Inter-VLAN Routing'],
        'hasDhcp': False, 'hasAcl': False, 'hasRouter': True,
        'departments': [
            {'ar': 'المبيعات (Sales)', 'site': 'LAN', 'vlan': 10, 'devices': ['PC1..PC4', 'Printer-Sales']},
            {'ar': 'الموارد البشرية (HR)', 'site': 'LAN', 'vlan': 20, 'devices': ['PC5..PC8', 'Printer-HR']},
        ],
        'workOrders': ['تهيئة VLAN 10 وVLAN 20 على SW1 وتمريرهما على ether15 كمنفذ Trunk.', 'إنشاء واجهات vlan10 (.10.1) وvlan20 (.20.1) على R1.', 'التحقق من الاتصال بين المبيعات والموارد البشرية والطابعتين.'],
        'incident': 'في ملف Packet Tracer الأصلي كان جهاز يحمل عنوان 192.168.10.1 وآخر 192.168.20.1 المتعارضين مع بوابتي الراوتر؛ تم تصحيحهما في GNS3 إلى .10.11 و.20.11 لمنع تعارض العناوين.',
        'policies': [{'site': 'LAN', 'source': 'VLAN10 (Sales)', 'destination': 'VLAN20 (HR)', 'protocol': 'IPv4', 'ports': 'any', 'ingress': 'vlan10', 'egress': 'vlan20', 'decision': 'ALLOW', 'reason': 'توجيه Inter-VLAN مفتوح بين القسمين دون ACL تقييد.'}],
        'tests': [
            {'task': 'فحص منافذ Trunk وAccess على SW1', 'command': '/interface bridge vlan print detail without-paging', 'expected': 'ether15 موسوم في VLAN 10 و20، ومنافذ 1–5 في VLAN 10 و6–10 في VLAN 20.'},
            {'task': 'اختبار الاتصال بين القسمين عبر الراوتر', 'command': 'ping 192.168.20.2 -c 3\nping 192.168.20.5 -c 3', 'expected': 'من PC1 (VLAN 10): نجاح Ping إلى PC5 (192.168.20.2) وطابعة HR (192.168.20.5).'},
        ],
        'mappingNotes': [
            'واجهة الراوتر الفرعية `GigabitEthernet0/0.10` و`encapsulation dot1Q 10` تقابلها `/interface vlan add name=vlan10 interface=ether1 vlan-id=10`.',
            'منفذ السويتش `Fa0/15` المضبوط كـ Trunk في `Project 2.pkt` قوبل بـ `ether15` على SW1.',
            'تم تصحيح تعارض IP جهازي PC0 (.10.1) وPC5(1) (.20.1) مع عنواني الراوتر ليصبحا .10.11 و.20.11.',
        ],
        'packetWalk': '# مسار الحزمة من PC1 إلى Printer-HR\n\n- يرسل PC1 (192.168.10.11) إلى 192.168.20.5 عبر بوابته 192.168.10.1.\n- يستقبل SW1 الإطار على ether1 (PVID 10) ويرسله موسومًا بـ 802.1Q عبر ether15 إلى R1.\n- يوجّه R1 الحزمة من vlan10 إلى vlan20 ويعيدها موسومة لـ VLAN 20 إلى SW1 ثم غير موسومة إلى ether10 (Printer-HR).',
        'builder': b, 'scene': (1200, 900),
    }


def build_e04_office_dhcp_large():
    ident = 'e04-office-dhcp-large'
    b = make_builder(ident)
    b['node']('DHCP-Server', 'router', 0, -280, 2)
    b['node']('SW1', 'switch', 0, -60, 26)
    b['connect']('DHCP-Server', 1, 'SW1', 25, 'LAN gateway 192.168.1.1/24')
    b['addr']('DHCP-Server', 'ether1', '192.168.1.1/24')

    b['node']('Server1', 'vpcs-server', 340, -280, 1, role='server', label_text='Server1\n192.168.1.10/24')
    b['connect']('SW1', 1, 'Server1', 1, 'Static server (.10)')
    b['set_vpcs']('Server1', ip='192.168.1.10', prefix=24, gw='192.168.1.1')
    b['addr']('Server1', 'eth0', '192.168.1.10/24')

    for i in range(1, 22):
        pc = f'PC{i}'
        col = (i - 1) % 7
        row = (i - 1) // 7
        b['node'](pc, 'pc', -480 + col * 160, 160 + row * 145, 1, label_text=f'{pc}\nDHCP')
        b['connect']('SW1', i + 1, pc, 1, 'DHCP client')
        b['set_vpcs'](pc, dhcp=True)
        b['addr'](pc, 'eth0', 'DHCP (192.168.1.11-254)')

    r1 = base_config('DHCP-Server') + [
        '/system note set show-at-login=yes note="Unauthorized Access Prohibited"',
        '/ip settings set ip-forward=yes',
        '/ip address add address=192.168.1.1/24 interface=ether1',
        '/ip pool add name=OFFICE_PC ranges=192.168.1.11-192.168.1.254',
        '/ip dhcp-server add name=dhcp1 interface=ether1 address-pool=OFFICE_PC lease-time=8h disabled=no',
        '/ip dhcp-server network add address=192.168.1.0/24 gateway=192.168.1.1 dns-server=8.8.8.8',
        '/ip firewall filter add chain=input connection-state=established,related action=accept',
        '/ip firewall filter add chain=input connection-state=invalid action=drop',
        '/ip firewall filter add chain=input in-interface=ether1 protocol=udp dst-port=67 action=accept',
        '/ip firewall filter add chain=input in-interface=ether1 protocol=icmp action=accept',
        '/ip firewall filter add chain=input action=drop',
        '/ip dhcp-server lease print without-paging',
    ]
    b['configs']['DHCP-Server'] = '\n'.join(r1) + '\n'
    b['configs']['SW1'] = switch_plain_rsc('SW1', list(range(1, 23)) + [25])

    b['drawing']('title', -560, -400, 1120, 80, '<text x="560" y="34" text-anchor="middle" font-family="sans-serif" font-size="24" font-weight="bold" fill="#17233d">04 | Expanded Office LAN — Central Router DHCP (24 Nodes)</text><text x="560" y="62" text-anchor="middle" font-family="sans-serif" font-size="16" fill="#334155">DHCP-Server 192.168.1.1/24 | Pool OFFICE_PC .11-.254 | 21 PCs + Server1 (.10)</text>')
    b['drawing']('lan', -560, 85, 1120, 460, '<rect x="0" y="0" width="1120" height="460" rx="18" fill="#dbeafe" fill-opacity="0.45" stroke="#64748b" stroke-width="2"/><text x="20" y="28" font-family="sans-serif" font-size="16" font-weight="bold" fill="#1e293b">Office Floor 192.168.1.0/24 — 21 Workstations (DHCP)</text>')

    return {
        'id': ident, 'number': 4, 'count': 24, 'chrCount': 2,
        'ptSource': 'DHCP/Project Hossam Majrashi DHCP.pkt + DHCP/Project dtcp.txt',
        'title': 'شبكة مكتب موسعة — خادم DHCP مركزي',
        'en': 'Expanded Office LAN with Central DHCP Server (24 Nodes)',
        'businessAr': 'مشروع Packet Tracer منقول إلى GNS3 — توزيع DHCP لـ 21 جهازًا وخادم ثابت',
        'description': 'نسخة موسعة من شبكة المكتب تضم راوتر DHCP-Server، وسويتش بـ 26 منفذًا، وخادم Server1 بعنوان ثابت 192.168.1.10، و21 جهاز حاسوب تحصل على عناوينها تلقائيًا من نطاق OFFICE_PC.',
        'delta': 'معالجة مشكلة عناوين APIPA (169.254.x.x) الموجودة في ملف Packet Tracer عبر تفعيل عملاء DHCP والتحقق من تأجير الـ 21 جهازًا.',
        'skills': ['GNS3', 'RouterOS 7', 'VPCS', 'DHCP Pool', '24-Node LAN'],
        'hasDhcp': True, 'hasAcl': False, 'hasRouter': True,
        'departments': [{'ar': 'محطات عمل المكتب', 'site': 'Office', 'vlan': 1, 'devices': ['PC1..PC21', 'Server1']}],
        'workOrders': ['تهيئة DHCP-Server بنطاق OFFICE_PC (192.168.1.11–.254).', 'ربط 21 جهازًا وخادمًا ثابتًا (192.168.1.10) عبر منافذ SW1 1–22.', 'تأكيد استبدال عناوين APIPA بعناوين صالحة عبر DHCP ونجاح Ping إلى Server1.'],
        'incident': 'في ملف Packet Tracer الأصلي بقيت الحواسيب على عناوين 169.254.x.x لعدم طلب DHCP؛ في GNS3 تنفّذ الحواسيب ip dhcp وتأخذ عناوينها فعليًا.',
        'policies': [{'site': 'Office', 'source': 'PC1..PC21', 'destination': 'Server1 (192.168.1.10)', 'protocol': 'IPv4', 'ports': 'any', 'ingress': 'ether2-22', 'egress': 'ether1', 'decision': 'ALLOW', 'reason': 'شبكة موحدة بدون عزل بين الأجهزة.'}],
        'tests': [
            {'task': 'التحقق من تأجير 21 عنوانًا على DHCP-Server', 'command': '/ip dhcp-server lease print without-paging', 'expected': 'ظهور 21 lease نشطة ضمن 192.168.1.11–192.168.1.254.'},
            {'task': 'اتصال الحواسيب بالبوابة والخادم', 'command': 'show ip\nping 192.168.1.10 -c 3\nping 192.168.1.1 -c 3', 'expected': 'عدم ظهور 169.254.x.x ونجاح Ping إلى Server1 والبوابة.'},
        ],
        'mappingNotes': [
            'حُفظت أسماء الأجهزة وتوزيع المنافذ من `Project Hossam Majrashi DHCP.pkt`: Server1 على ether1، والحواسيب الـ21 على ether2–22، والراوتر على ether25.',
            'كلمة المرور المشفرة القديمة Type 5 لم تُنسخ؛ استُبدلت بـ LabPassword محلي عبر Console.',
        ],
        'packetWalk': '# مسار طلب DHCP والاتصال بالخادم\n\n- يبث كل حاسوب طلب DHCP Discover عبر SW1 إلى DHCP-Server على ether25.\n- يخصص DHCP-Server عنوانًا فريدًا من OFFICE_PC خارج النطاق المحجوز .1–.10.\n- يتواصل الحاسوب مع Server1 (192.168.1.10) مباشرة عبر SW1.',
        'builder': b, 'scene': (1450, 1200),
    }


def build_e05_two_network_routing():
    ident = 'e05-two-network-routing'
    b = make_builder(ident)
    b['node']('R1', 'router', 0, -180, 2)
    b['node']('SW1', 'switch', -320, 0, 26)
    b['node']('SW2', 'switch', 320, 0, 26)
    b['connect']('SW1', 24, 'R1', 1, 'LAN A 192.168.10.5/24')
    b['connect']('SW2', 24, 'R1', 2, 'LAN B 192.168.1.5/24')
    b['addr']('R1', 'ether1', '192.168.10.5/24')
    b['addr']('R1', 'ether2', '192.168.1.5/24')

    lan_a = [
        ('PC1', 'pc', 1, '192.168.10.1', -520, 210),
        ('PC2', 'pc', 2, '192.168.10.2', -390, 210),
        ('PC3', 'pc', 3, '192.168.10.3', -260, 210),
        ('PC4', 'pc', 4, '192.168.10.4', -130, 210),
        ('Printer1', 'printer', 6, '192.168.10.7', -325, 340),
    ]
    for name, kind, port, ip, x, y in lan_a:
        b['node'](name, kind, x, y, 1, role=kind, label_text=f'{name}\n{ip}/24')
        b['connect']('SW1', port, name, 1, 'LAN A 192.168.10.0/24')
        b['set_vpcs'](name, ip=ip, prefix=24, gw='192.168.10.5')
        b['addr'](name, 'eth0', f'{ip}/24')

    lan_b = [
        ('PC5', 'pc', 1, '192.168.1.1', 130, 210),
        ('PC6', 'pc', 2, '192.168.1.2', 260, 210),
        ('PC7', 'pc', 3, '192.168.1.3', 390, 210),
        ('PC8', 'pc', 4, '192.168.1.4', 520, 210),
        ('Printer2', 'printer', 6, '192.168.1.7', 325, 340),
    ]
    for name, kind, port, ip, x, y in lan_b:
        b['node'](name, kind, x, y, 1, role=kind, label_text=f'{name}\n{ip}/24')
        b['connect']('SW2', port, name, 1, 'LAN B 192.168.1.0/24')
        b['set_vpcs'](name, ip=ip, prefix=24, gw='192.168.1.5')
        b['addr'](name, 'eth0', f'{ip}/24')

    r1 = base_config('R1') + [
        '/system note set show-at-login=yes note="Unauthorized Access Prohibited"',
        '/ip settings set ip-forward=yes',
        '/ip address add address=192.168.10.5/24 interface=ether1',
        '/ip address add address=192.168.1.5/24 interface=ether2',
        '/ip firewall filter add chain=input connection-state=established,related action=accept',
        '/ip firewall filter add chain=input connection-state=invalid action=drop',
        '/ip firewall filter add chain=input protocol=icmp src-address=192.168.0.0/16 action=accept',
        '/ip firewall filter add chain=input action=drop',
        '/ip route print detail without-paging',
    ]
    b['configs']['R1'] = '\n'.join(r1) + '\n'
    b['configs']['SW1'] = switch_plain_rsc('SW1', [1, 2, 3, 4, 6, 24])
    b['configs']['SW2'] = switch_plain_rsc('SW2', [1, 2, 3, 4, 6, 24])

    b['drawing']('title', -580, -320, 1160, 80, '<text x="580" y="34" text-anchor="middle" font-family="sans-serif" font-size="24" font-weight="bold" fill="#17233d">05 | Two-Network Connectivity — Single Router</text><text x="580" y="62" text-anchor="middle" font-family="sans-serif" font-size="16" fill="#334155">Network A: 192.168.10.0/24 (GW .10.5) &lt;-- R1 --&gt; Network B: 192.168.1.0/24 (GW .1.5)</text>')
    b['drawing']('neta', -590, 120, 540, 300, '<rect x="0" y="0" width="540" height="300" rx="16" fill="#dbeafe" fill-opacity="0.5" stroke="#3b82f6" stroke-width="2"/><text x="20" y="28" font-family="sans-serif" font-size="16" font-weight="bold" fill="#1e3a8a">Network A | 192.168.10.0/24 | GW 192.168.10.5</text>')
    b['drawing']('netb', 50, 120, 540, 300, '<rect x="0" y="0" width="540" height="300" rx="16" fill="#d1fae5" fill-opacity="0.5" stroke="#10b981" stroke-width="2"/><text x="20" y="28" font-family="sans-serif" font-size="16" font-weight="bold" fill="#065f46">Network B | 192.168.1.0/24 | GW 192.168.1.5</text>')

    return {
        'id': ident, 'number': 5, 'count': 13, 'chrCount': 3,
        'ptSource': 'Two-Network Connectivity Project/1.pkt',
        'title': 'ربط شبكتين محليتين عبر راوتر واحد',
        'en': 'Two-Network Connectivity via Single Router',
        'businessAr': 'مشروع Packet Tracer منقول إلى GNS3 — توجيه مباشر بين شبكتين عبر منفذَي راوتر',
        'description': 'راوتر واحد يربط شبكتين منفصلتين (192.168.10.0/24 و192.168.1.0/24) عبر سويتشين، تضم كل شبكة أربعة حواسيب وطابعة، مع البوابات 192.168.10.5 و192.168.1.5 كما في التصميم الأصلي.',
        'delta': 'نقل مشروع Two-Network Connectivity إلى GNS3 مع إعادة بناء السويتشين والراوتر والحواسيب والطابعتين بنفس العناوين والمنافذ.',
        'skills': ['GNS3', 'RouterOS 7', 'VPCS', 'Connected Routing', 'Dual-LAN'],
        'hasDhcp': False, 'hasAcl': False, 'hasRouter': True,
        'departments': [
            {'ar': 'الشبكة الأولى (192.168.10.0/24)', 'site': 'LAN-A', 'vlan': 1, 'devices': ['PC1..PC4', 'Printer1']},
            {'ar': 'الشبكة الثانية (192.168.1.0/24)', 'site': 'LAN-B', 'vlan': 1, 'devices': ['PC5..PC8', 'Printer2']},
        ],
        'workOrders': ['ضبط واجهتي R1 على ether1 (192.168.10.5) وether2 (192.168.1.5).', 'ضبط البوابة الافتراضية على أجهزة كل شبكة لتشير إلى منفذ R1 المقابل.', 'اختبار اتصال أجهزة الشبكة الأولى بحواسيب وطابعة الشبكة الثانية.'],
        'incident': 'إذا نجح الاتصال داخل كل سويتش وفشل بين الشبكتين، راجع البوابة الافتراضية (.10.5 / .1.5) وتأكد من ip-forward=yes على R1.',
        'policies': [{'site': 'R1', 'source': '192.168.10.0/24', 'destination': '192.168.1.0/24', 'protocol': 'IPv4', 'ports': 'any', 'ingress': 'ether1', 'egress': 'ether2', 'decision': 'ALLOW', 'reason': 'توجيه مباشر للشبكات المتصلة على R1 دون قوائم منع.'}],
        'tests': [
            {'task': 'فحص جدول التوجيه المتصل على R1', 'command': '/ip route print detail without-paging', 'expected': 'وجود المسارين المتصلين 192.168.10.0/24 على ether1 و192.168.1.0/24 على ether2.'},
            {'task': 'اختبار الاتصال عبر الراوتر بين الشبكتين', 'command': 'ping 192.168.1.1 -c 3\nping 192.168.1.7 -c 3', 'expected': 'من PC1 (192.168.10.1): نجاح Ping إلى PC5 (192.168.1.1) والطابعة Printer2 (192.168.1.7).'},
        ],
        'mappingNotes': [
            'منفذا الراوتر Gi0/0 وGi0/1 قوبلا بـ ether1 وether2 على R1، ومنافذ السويتشين Fa0/24 قوبلت بـ ether24.',
            'العناوين غير المألوفة للبوابات (.10.5 و.1.5) حُفظت كما أنشأها المستخدم تمامًا في `1.pkt`.',
        ],
        'packetWalk': '# مسار الحزمة من PC1 (192.168.10.1) إلى Printer2 (192.168.1.7)\n\n- يرسل PC1 الحزمة إلى بوابته 192.168.10.5 عبر SW1 (ether1 -> ether24).\n- يوجه R1 الحزمة مباشرة من ether1 إلى ether2 لكون 192.168.1.0/24 شبكة متصلة.\n- يمررها SW2 من ether24 إلى ether6 لتصل إلى Printer2 ويعود الرد بالعكس.',
        'builder': b, 'scene': (1450, 950),
    }


def build_e06_business_secure_acl():
    ident = 'e06-business-secure-acl'
    b = make_builder(ident)
    b['node']('R1', 'router', 0, -260, 2)
    b['node']('SW1', 'switch', 0, -60, 26)
    b['connect']('R1', 1, 'SW1', 24, '802.1Q trunk VLAN 10,20,30')
    b['addr']('R1', 'vlan10', '192.168.10.1/24', 10)
    b['addr']('R1', 'vlan20', '192.168.20.1/24', 20)
    b['addr']('R1', 'vlan30', '192.168.30.1/24', 30)

    groups = [
        ('HR', 10, [1, 2, 3], -480),
        ('SALES', 20, [4, 5, 6], -60),
        ('IT', 30, [7, 8, 9], 360),
    ]
    for dept, vlan, ports, base_x in groups:
        for idx, port in enumerate(ports, 1):
            name = f'{dept}-PC{idx}'
            b['node'](name, 'pc', base_x + (idx - 1) * 110, 210, 1, label_text=f'{name}\nVLAN {vlan}')
            b['connect']('SW1', port, name, 1, f'Access VLAN {vlan}')
            b['set_vpcs'](name, dhcp=True)
            b['addr'](name, 'eth0', f'DHCP (192.168.{vlan}.2-254)', vlan)

    r1 = base_config('R1') + [
        '/system note set show-at-login=yes note="Unauthorized Access Prohibited"',
        '/ip settings set ip-forward=yes',
        '/interface list add name=LAN',
        '/interface vlan add name=vlan10 interface=ether1 vlan-id=10',
        '/interface vlan add name=vlan20 interface=ether1 vlan-id=20',
        '/interface vlan add name=vlan30 interface=ether1 vlan-id=30',
        '/interface list member add list=LAN interface=vlan10',
        '/interface list member add list=LAN interface=vlan20',
        '/interface list member add list=LAN interface=vlan30',
        '/ip address add address=192.168.10.1/24 interface=vlan10',
        '/ip address add address=192.168.20.1/24 interface=vlan20',
        '/ip address add address=192.168.30.1/24 interface=vlan30',
        '/ip pool add name=HR ranges=192.168.10.2-192.168.10.254',
        '/ip pool add name=SALES ranges=192.168.20.2-192.168.20.254',
        '/ip pool add name=IT ranges=192.168.30.2-192.168.30.254',
        '/ip dhcp-server add name=dhcp-hr interface=vlan10 address-pool=HR lease-time=8h disabled=no',
        '/ip dhcp-server add name=dhcp-sales interface=vlan20 address-pool=SALES lease-time=8h disabled=no',
        '/ip dhcp-server add name=dhcp-it interface=vlan30 address-pool=IT lease-time=8h disabled=no',
        '/ip dhcp-server network add address=192.168.10.0/24 gateway=192.168.10.1',
        '/ip dhcp-server network add address=192.168.20.0/24 gateway=192.168.20.1',
        '/ip dhcp-server network add address=192.168.30.0/24 gateway=192.168.30.1',
        '/ip firewall filter add chain=input connection-state=established,related action=accept',
        '/ip firewall filter add chain=input connection-state=invalid action=drop',
        '/ip firewall filter add chain=input in-interface-list=LAN protocol=udp dst-port=67 action=accept',
        '/ip firewall filter add chain=input in-interface-list=LAN protocol=icmp action=accept',
        '/ip firewall filter add chain=input action=drop',
        '/ip firewall filter add chain=forward connection-state=established,related action=accept',
        '/ip firewall filter add chain=forward connection-state=invalid action=drop',
        '/ip firewall filter add chain=forward in-interface=vlan10 dst-address=192.168.30.0/24 action=drop comment="Block HR to IT"',
        '/ip firewall filter add chain=forward in-interface-list=LAN out-interface-list=LAN action=accept',
        '/ip firewall filter add chain=forward action=drop',
        '/ip firewall filter print without-paging',
    ]
    b['configs']['R1'] = '\n'.join(r1) + '\n'
    b['configs']['SW1'] = switch_vlan_rsc('SW1', 24, [(10, [1, 2, 3]), (20, [4, 5, 6]), (30, [7, 8, 9])])

    b['drawing']('title', -580, -390, 1180, 80, '<text x="590" y="34" text-anchor="middle" font-family="sans-serif" font-size="24" font-weight="bold" fill="#17233d">06 | Business Secure Network — VLANs, DHCP &amp; Firewall ACL</text><text x="590" y="62" text-anchor="middle" font-family="sans-serif" font-size="16" fill="#334155">VLAN 10 HR (blocked from IT) | VLAN 20 SALES | VLAN 30 IT (full access)</text>')
    b['drawing']('hr', -540, 110, 340, 210, '<rect x="0" y="0" width="340" height="210" rx="16" fill="#fee2e2" fill-opacity="0.55" stroke="#ef4444" stroke-width="2"/><text x="170" y="28" text-anchor="middle" font-family="sans-serif" font-size="16" font-weight="bold" fill="#991b1b">HR | VLAN 10 | 192.168.10.0/24</text>')
    b['drawing']('sales', -120, 110, 340, 210, '<rect x="0" y="0" width="340" height="210" rx="16" fill="#dbeafe" fill-opacity="0.55" stroke="#3b82f6" stroke-width="2"/><text x="170" y="28" text-anchor="middle" font-family="sans-serif" font-size="16" font-weight="bold" fill="#1e3a8a">SALES | VLAN 20 | 192.168.20.0/24</text>')
    b['drawing']('it', 300, 110, 340, 210, '<rect x="0" y="0" width="340" height="210" rx="16" fill="#d1fae5" fill-opacity="0.55" stroke="#10b981" stroke-width="2"/><text x="170" y="28" text-anchor="middle" font-family="sans-serif" font-size="16" font-weight="bold" fill="#065f46">IT | VLAN 30 | 192.168.30.0/24</text>')

    return {
        'id': ident, 'number': 6, 'count': 11, 'chrCount': 2,
        'ptSource': 'Business Secure Network Design/1.pkt + Business Secure Network Design.txt',
        'title': 'تصميم شبكة أعمال آمنة — VLANs وDHCP وسياسة ACL',
        'en': 'Business Secure Network: VLANs, DHCP & Firewall ACL',
        'businessAr': 'مشروع Packet Tracer منقول إلى GNS3 — استكمال الربط والتوجيه والسياسة الأمنية',
        'description': 'شبكة شركة بثلاثة أقسام (HR وSales وIT) عبر VLANs 10 و20 و30، مع خادم DHCP لكل قسم على R1، وقواعد جدار ناري تمنع HR من الوصول إلى IT بينما يملك IT صلاحية كاملة.',
        'delta': 'تحويل تصميم Business Secure Network المكتوب إلى شبكة GNS3 عاملة بالكامل مع سياسة Stateful Firewall تمنع HR->IT وتسمح بردود IT->HR.',
        'skills': ['GNS3', 'RouterOS 7', 'VPCS', '802.1Q', 'DHCP', 'Firewall ACL'],
        'hasDhcp': True, 'hasAcl': True, 'hasRouter': True,
        'departments': [
            {'ar': 'الموارد البشرية (HR)', 'site': 'Office', 'vlan': 10, 'devices': ['HR-PC1..3']},
            {'ar': 'المبيعات (SALES)', 'site': 'Office', 'vlan': 20, 'devices': ['SALES-PC1..3']},
            {'ar': 'تقنية المعلومات (IT)', 'site': 'Office', 'vlan': 30, 'devices': ['IT-PC1..3']},
        ],
        'workOrders': ['ربط الحواسيب الـ9 على منافذ 1–9 وتفعيل Trunk على ether24.', 'إنشاء 3 خوادم DHCP للأقسام 10 و20 و30 على R1.', 'تطبيق قاعدة المنع HR -> IT مع إبقاء وصول IT إلى الجميع واختبار السماح والمنع.'],
        'incident': 'إذا استجاب HR لـ IT وفشل IT->HR، تأكد أن قاعدة established,related تسبق قاعدة drop in-interface=vlan10.',
        'policies': [
            {'site': 'R1', 'source': 'VLAN10 (HR)', 'destination': 'VLAN30 (IT)', 'protocol': 'IPv4', 'ports': 'any', 'ingress': 'vlan10', 'egress': 'vlan30', 'decision': 'DENY', 'reason': 'سياسة العزل الأمني: HR لا يبدأ اتصالًا نحو شبكة IT.'},
            {'site': 'R1', 'source': 'VLAN10 (HR)', 'destination': 'VLAN20 (SALES)', 'protocol': 'IPv4', 'ports': 'any', 'ingress': 'vlan10', 'egress': 'vlan20', 'decision': 'ALLOW', 'reason': 'التواصل مسموح مع قسم المبيعات.'},
            {'site': 'R1', 'source': 'VLAN30 (IT)', 'destination': 'VLAN10/20', 'protocol': 'IPv4', 'ports': 'any', 'ingress': 'vlan30', 'egress': 'LAN', 'decision': 'ALLOW', 'reason': 'فريق IT يملك صلاحية الإدارة والدعم للجميع.'},
        ],
        'tests': [
            {'task': 'حصول الأقسام الثلاثة على عناوين DHCP', 'command': '/ip dhcp-server lease print without-paging', 'expected': 'حصول HR على .10.x وSALES على .20.x وIT على .30.x.'},
            {'task': 'إثبات منع HR -> IT والسماح لـ IT -> HR وHR -> SALES', 'command': '# From HR-PC1: ping IT-PC1 (must fail) & SALES-PC1 (must pass)\n# From IT-PC1: ping HR-PC1 (must pass)', 'expected': 'فشل Ping من HR إلى IT بنسبة 100%، ونجاحه من HR إلى SALES ومن IT إلى HR.'},
        ],
        'mappingNotes': [
            'في ملف `Business Secure Network Design/1.pkt` كانت الأجهزة موضوعة دون كابلات؛ استُكمل الربط والإعدادات حرفيًا من `Business Secure Network Design.txt`.',
            'قائمة `access-list 100 deny ip 192.168.10.0 0.0.0.255 192.168.30.0 0.0.0.255` في Cisco نُفذت في RouterOS عبر Stateful `chain=forward` مع قبول `established,related` أولًا كي تعمل ردود IT -> HR بسلاسة.',
            'تم تفعيل `edge=yes bpdu-guard=yes` على منافذ الحواسيب لحماية السويتش من الحلقات.',
        ],
        'packetWalk': '# مسار الحزمة وسياسة Firewall\n\n- عند إرسال HR-PC1 (192.168.10.x) إلى IT-PC1 (192.168.30.x)، تصل الحزمة إلى R1 عبر vlan10، وتطابق قاعدة drop للقادم من vlan10 إلى 192.168.30.0/24 فتُرفض.\n- عند إرسال IT-PC1 إلى HR-PC1، تُقبل الحزمة عبر قاعدة LAN->LAN، وتعود ردود HR-PC1 عبر قاعدة established,related الأولى.',
        'builder': b, 'scene': (1380, 900),
    }


def build_e07_ospf_two_routers():
    ident = 'e07-ospf-two-routers'
    b = make_builder(ident)
    b['node']('R1', 'router', -200, -180, 2)
    b['node']('R2', 'router', 200, -180, 2)
    b['node']('SW1', 'switch', -280, 20, 26)
    b['node']('SW2', 'switch', 280, 20, 26)
    b['connect']('R1', 1, 'R2', 1, 'OSPF Area 0 transit 192.168.12.0/24')
    b['connect']('R1', 2, 'SW1', 3, 'LAN1 192.168.1.1/24')
    b['connect']('R2', 2, 'SW2', 3, 'LAN2 192.168.2.1/24')
    b['addr']('R1', 'ether1', '192.168.12.1/24')
    b['addr']('R1', 'ether2', '192.168.1.1/24')
    b['addr']('R2', 'ether1', '192.168.12.2/24')
    b['addr']('R2', 'ether2', '192.168.2.1/24')

    lan1 = [
        ('PC1', 'pc', 1, '192.168.1.2', -540, 240),
        ('PC2', 'pc', 2, '192.168.1.3', -410, 240),
        ('PC3', 'pc', 4, '192.168.1.4', -280, 240),
        ('PC4', 'pc', 5, '192.168.1.5', -150, 240),
        ('Printer1', 'printer', 6, '192.168.1.6', -345, 370),
    ]
    for name, kind, port, ip, x, y in lan1:
        b['node'](name, kind, x, y, 1, role=kind, label_text=f'{name}\n{ip}/24')
        b['connect']('SW1', port, name, 1, 'LAN 192.168.1.0/24')
        b['set_vpcs'](name, ip=ip, prefix=24, gw='192.168.1.1')
        b['addr'](name, 'eth0', f'{ip}/24')

    lan2 = [
        ('PC5', 'pc', 1, '192.168.2.2', 150, 240),
        ('PC6', 'pc', 2, '192.168.2.3', 280, 240),
        ('PC7', 'pc', 4, '192.168.2.4', 410, 240),
        ('PC8', 'pc', 5, '192.168.2.5', 540, 240),
        ('Printer2', 'printer', 6, '192.168.2.6', 345, 370),
    ]
    for name, kind, port, ip, x, y in lan2:
        b['node'](name, kind, x, y, 1, role=kind, label_text=f'{name}\n{ip}/24')
        b['connect']('SW2', port, name, 1, 'LAN 192.168.2.0/24')
        b['set_vpcs'](name, ip=ip, prefix=24, gw='192.168.2.1')
        b['addr'](name, 'eth0', f'{ip}/24')

    for n in (1, 2):
        r = f'R{n}'
        lines = base_config(r) + [
            '/system note set show-at-login=yes note="Unauthorized Access Prohibited"',
            '/ip settings set ip-forward=yes',
            f'/ip address add address=192.168.12.{n}/24 interface=ether1',
            f'/ip address add address=192.168.{n}.1/24 interface=ether2',
            f'/routing ospf instance add name=ospf-v2 version=2 router-id=192.168.12.{n}',
            '/routing ospf area add name=backbone instance=ospf-v2 area-id=0.0.0.0',
            '/routing ospf interface-template add area=backbone interfaces=ether1 networks=192.168.12.0/24 type=broadcast',
            f'/routing ospf interface-template add area=backbone interfaces=ether2 networks=192.168.{n}.0/24 passive',
            '/ip firewall filter add chain=input connection-state=established,related action=accept',
            '/ip firewall filter add chain=input connection-state=invalid action=drop',
            f'/ip firewall filter add chain=input in-interface=ether1 src-address=192.168.12.{3 - n} protocol=ospf action=accept comment="OSPF peer"',
            '/ip firewall filter add chain=input protocol=icmp src-address=192.168.0.0/16 action=accept',
            '/ip firewall filter add chain=input action=drop',
            '/routing ospf neighbor print detail without-paging',
            '/ip route print detail without-paging',
        ]
        b['configs'][r] = '\n'.join(lines) + '\n'
    b['configs']['SW1'] = switch_plain_rsc('SW1', [1, 2, 3, 4, 5, 6])
    b['configs']['SW2'] = switch_plain_rsc('SW2', [1, 2, 3, 4, 5, 6])

    b['drawing']('title', -600, -340, 1200, 80, '<text x="600" y="34" text-anchor="middle" font-family="sans-serif" font-size="24" font-weight="bold" fill="#17233d">07 | Two-Router OSPFv2 Area 0 Lab</text><text x="600" y="62" text-anchor="middle" font-family="sans-serif" font-size="16" fill="#334155">192.168.1.0/24 &lt;-- R1 (192.168.12.1) == OSPF Area 0 == R2 (192.168.12.2) --&gt; 192.168.2.0/24</text>')
    b['drawing']('l1', -610, 150, 540, 300, '<rect x="0" y="0" width="540" height="300" rx="16" fill="#dbeafe" fill-opacity="0.5" stroke="#3b82f6" stroke-width="2"/><text x="20" y="28" font-family="sans-serif" font-size="16" font-weight="bold" fill="#1e3a8a">Site 1 | 192.168.1.0/24 | GW 192.168.1.1</text>')
    b['drawing']('l2', 70, 150, 540, 300, '<rect x="0" y="0" width="540" height="300" rx="16" fill="#d1fae5" fill-opacity="0.5" stroke="#10b981" stroke-width="2"/><text x="20" y="28" font-family="sans-serif" font-size="16" font-weight="bold" fill="#065f46">Site 2 | 192.168.2.0/24 | GW 192.168.2.1</text>')

    return {
        'id': ident, 'number': 7, 'count': 14, 'chrCount': 4,
        'ptSource': 'OSPF-3/1.pkt + OSPF-3/New Text Document.txt',
        'title': 'توجيه ديناميكي بين شبكتين — OSPFv2 Area 0',
        'en': 'Two-Router OSPFv2 Area 0 Lab',
        'businessAr': 'مشروع Packet Tracer منقول إلى GNS3 — تبادل المسارات عبر OSPF بين راوترين',
        'description': 'راوتران R1 وR2 متصلان عبر شبكة 192.168.12.0/24 ببروتوكول OSPFv2 Area 0، مع شبكتين محليتين (192.168.1.0/24 و192.168.2.0/24) تضم كل منهما 4 حواسيب وطابعة.',
        'delta': 'نقل مختبر OSPF-3 إلى GNS3 مع قوالب OSPF في RouterOS 7 وجعل واجهات الشبكات المحلية passive وإثبات التقارب وانقطاع الوصلة.',
        'skills': ['GNS3', 'RouterOS 7', 'VPCS', 'OSPFv2 Area 0', 'Dynamic Routing'],
        'hasDhcp': False, 'hasAcl': False, 'hasRouter': True,
        'departments': [
            {'ar': 'الشبكة الأولى (192.168.1.0/24)', 'site': 'Site-1', 'vlan': 1, 'devices': ['PC1..PC4', 'Printer1']},
            {'ar': 'الشبكة الثانية (192.168.2.0/24)', 'site': 'Site-2', 'vlan': 1, 'devices': ['PC5..PC8', 'Printer2']},
        ],
        'workOrders': ['ربط R1 وR2 على 192.168.12.0/24 وتفعيل OSPF Area 0.', 'إعلان 192.168.1.0/24 و192.168.2.0/24 كواجهات passive.', 'اختبار تعلم المسارات والاتصال بين الموقعين ثم اختبار انقطاع وصلة R1-R2 واستعادتها.'],
        'incident': 'إذا لم تظهر جيرة Full، افحص قاعدة input التي تسمح ببروتوكول ospf على ether1 وتطابق area-id 0.0.0.0.',
        'policies': [{'site': 'OSPF', 'source': '192.168.1.0/24', 'destination': '192.168.2.0/24', 'protocol': 'IPv4', 'ports': 'any', 'ingress': 'routed', 'egress': 'routed', 'decision': 'ALLOW', 'reason': 'تبادل ديناميكي كامل عبر OSPF Area 0.'}],
        'tests': [
            {'task': 'قيام جيرة OSPF Full وتعلم المسار البعيد', 'command': '/routing ospf neighbor print detail without-paging\n/ip route print detail without-paging', 'expected': 'حالة Full على ether1 وتعلم 192.168.2.0/24 في R1 و192.168.1.0/24 في R2.'},
            {'task': 'اختبار Ping بين الشبكتين واختبار انقطاع الوصلة', 'command': 'ping 192.168.2.2 -c 3\nping 192.168.2.6 -c 3', 'expected': 'نجاح الاتصال بين PC1 والطابعة/الحواسيب في الشبكة الثانية قبل القطع وبعد الاستعادة.'},
        ],
        'mappingNotes': [
            'واجهتا Cisco `Fa0/0` و`Fa0/1` قوبلتا بـ `ether1` (الربط بين الراوترين) و`ether2` (الشبكة المحلية).',
            'تم تحويل `router ospf 1` و`network ... area 0` إلى `ospf instance` و`area` و`interface-template` في RouterOS 7.',
        ],
        'packetWalk': '# مسار الحزمة عبر OSPF\n\n- يتعلم R1 مسار 192.168.2.0/24 عبر الجار 192.168.12.2 من OSPF.\n- يرسل PC1 (192.168.1.2) إلى PC5 (192.168.2.2) عبر R1 -> 192.168.12.2 -> R2 -> SW2.',
        'builder': b, 'scene': (1500, 1000),
    }


def build_e08_ospf_two_branches():
    ident = 'e08-ospf-two-branches'
    b = make_builder(ident)
    b['node']('R1', 'router', -260, -240, 2)
    b['node']('R2', 'router', 260, -240, 2)
    b['node']('SW1', 'switch', -380, -30, 26)
    b['node']('SW2', 'switch', 380, -30, 26)
    b['connect']('R1', 2, 'R2', 2, 'OSPF Area 0 transit 10.0.0.0/30')
    b['connect']('R1', 1, 'SW1', 25, 'Branch 1 LAN 192.168.10.1/24')
    b['connect']('R2', 1, 'SW2', 25, 'Branch 2 LAN 192.168.20.1/24')
    b['addr']('R1', 'ether1', '192.168.10.1/24')
    b['addr']('R1', 'ether2', '10.0.0.1/30')
    b['addr']('R2', 'ether1', '192.168.20.1/24')
    b['addr']('R2', 'ether2', '10.0.0.2/30')
    b['addr']('SW1', 'br-lab', '192.168.10.3/24')
    b['addr']('SW2', 'br-lab', '192.168.20.3/24')

    # Dedicated CHR DHCP Servers matching Server0 (192.168.10.2) & Server1 (192.168.20.2)
    b['node']('DHCP-SRV1', 'server', -680, 130, 1, role='dhcp-server', label_text='DHCP-SRV1\n192.168.10.2/24')
    b['connect']('SW1', 7, 'DHCP-SRV1', 1, 'Branch 1 DHCP Server')
    b['addr']('DHCP-SRV1', 'ether1', '192.168.10.2/24')

    b['node']('DHCP-SRV2', 'server', 680, 130, 1, role='dhcp-server', label_text='DHCP-SRV2\n192.168.20.2/24')
    b['connect']('SW2', 7, 'DHCP-SRV2', 1, 'Branch 2 DHCP Server')
    b['addr']('DHCP-SRV2', 'ether1', '192.168.20.2/24')

    for i in range(1, 6):
        pc = f'PC{i}'
        b['node'](pc, 'pc', -680 + (i - 1) * 125, 290, 1, label_text=f'{pc}\nDHCP')
        b['connect']('SW1', i, pc, 1, 'Branch 1 DHCP client')
        b['set_vpcs'](pc, dhcp=True)
        b['addr'](pc, 'eth0', 'DHCP (192.168.10.20-69)')

    b['node']('Printer1', 'printer', -520, 420, 1, role='printer', label_text='Printer1\n192.168.10.10/24')
    b['connect']('SW1', 6, 'Printer1', 1, 'Static Printer 1')
    b['set_vpcs']('Printer1', ip='192.168.10.10', prefix=24, gw='192.168.10.1')
    b['addr']('Printer1', 'eth0', '192.168.10.10/24')

    b['node']('Phone1', 'phone', -280, 420, 1, role='phone', label_text='Phone1\nDHCP')
    b['connect']('SW1', 8, 'Phone1', 1, 'Branch 1 IP Phone')
    b['set_vpcs']('Phone1', dhcp=True)
    b['addr']('Phone1', 'eth0', 'DHCP (192.168.10.20-69)')

    for i in range(6, 11):
        pc = f'PC{i}'
        b['node'](pc, 'pc', 180 + (i - 6) * 125, 290, 1, label_text=f'{pc}\nDHCP')
        b['connect']('SW2', i - 5, pc, 1, 'Branch 2 DHCP client')
        b['set_vpcs'](pc, dhcp=True)
        b['addr'](pc, 'eth0', 'DHCP (192.168.20.20-69)')

    b['node']('Printer2', 'printer', 280, 420, 1, role='printer', label_text='Printer2\n192.168.20.10/24')
    b['connect']('SW2', 6, 'Printer2', 1, 'Static Printer 2')
    b['set_vpcs']('Printer2', ip='192.168.20.10', prefix=24, gw='192.168.20.1')
    b['addr']('Printer2', 'eth0', '192.168.20.10/24')

    b['node']('Phone2', 'phone', 520, 420, 1, role='phone', label_text='Phone2\nDHCP')
    b['connect']('SW2', 8, 'Phone2', 1, 'Branch 2 IP Phone')
    b['set_vpcs']('Phone2', dhcp=True)
    b['addr']('Phone2', 'eth0', 'DHCP (192.168.20.20-69)')

    for n in (1, 2):
        r = f'R{n}'
        net = f'192.168.{n * 10}'
        r_lines = base_config(r) + [
            '/system note set show-at-login=yes note="Unauthorized Access Prohibited"',
            '/ip settings set ip-forward=yes',
            f'/ip address add address={net}.1/24 interface=ether1',
            f'/ip address add address=10.0.0.{n}/30 interface=ether2',
            f'/routing ospf instance add name=ospf-v2 version=2 router-id={n}.{n}.{n}.{n}',
            '/routing ospf area add name=backbone instance=ospf-v2 area-id=0.0.0.0',
            '/routing ospf interface-template add area=backbone interfaces=ether2 networks=10.0.0.0/30 type=broadcast',
            f'/routing ospf interface-template add area=backbone interfaces=ether1 networks={net}.0/24 passive',
            '/ip firewall filter add chain=input connection-state=established,related action=accept',
            '/ip firewall filter add chain=input connection-state=invalid action=drop',
            f'/ip firewall filter add chain=input in-interface=ether2 src-address=10.0.0.{3 - n} protocol=ospf action=accept comment="OSPF peer"',
            '/ip firewall filter add chain=input protocol=icmp src-address=192.168.0.0/16 action=accept',
            '/ip firewall filter add chain=input protocol=icmp src-address=10.0.0.0/30 action=accept',
            '/ip firewall filter add chain=input action=drop',
            '/routing ospf neighbor print detail without-paging',
            '/ip route print detail without-paging',
        ]
        b['configs'][r] = '\n'.join(r_lines) + '\n'

        sw = f'SW{n}'
        sw_lines = base_config(sw) + [
            '/system note set show-at-login=yes note="Unauthorized Access Prohibited"',
            '/ip settings set ip-forward=no',
            '/interface bridge add name=br-lab protocol-mode=rstp vlan-filtering=no',
        ]
        for p in [1, 2, 3, 4, 5, 6, 7, 8, 25]:
            sw_lines.append(f'/interface bridge port add bridge=br-lab interface=ether{p} edge=yes')
        sw_lines += [
            f'/ip address add address={net}.3/24 interface=br-lab',
            f'/ip route add dst-address=0.0.0.0/0 gateway={net}.1',
        ]
        for p in list(range(9, 25)) + [26]:
            sw_lines.append(f'/interface ethernet set ether{p} disabled=yes')
        sw_lines.append('/interface bridge port print detail without-paging')
        b['configs'][sw] = '\n'.join(sw_lines) + '\n'

        srv = f'DHCP-SRV{n}'
        srv_lines = base_config(srv) + [
            '/system note set show-at-login=yes note="Unauthorized Access Prohibited"',
            '/ip settings set ip-forward=no',
            f'/ip address add address={net}.2/24 interface=ether1',
            f'/ip route add dst-address=0.0.0.0/0 gateway={net}.1',
            f'/ip pool add name=NET{n} ranges={net}.20-{net}.69',
            f'/ip dhcp-server add name=dhcp{n} interface=ether1 address-pool=NET{n} lease-time=8h disabled=no',
            f'/ip dhcp-server network add address={net}.0/24 gateway={net}.1 dns-server={net}.1',
            '/ip firewall filter add chain=input connection-state=established,related action=accept',
            '/ip firewall filter add chain=input connection-state=invalid action=drop',
            '/ip firewall filter add chain=input in-interface=ether1 protocol=udp dst-port=67 action=accept',
            '/ip firewall filter add chain=input protocol=icmp action=accept',
            '/ip firewall filter add chain=input action=drop',
            '/ip dhcp-server lease print without-paging',
        ]
        b['configs'][srv] = '\n'.join(srv_lines) + '\n'

    b['drawing']('title', -740, -370, 1480, 80, '<text x="740" y="34" text-anchor="middle" font-family="sans-serif" font-size="24" font-weight="bold" fill="#17233d">08 | Two-Branch OSPF + Dedicated DHCP Servers, Printers &amp; IP Phones</text><text x="740" y="62" text-anchor="middle" font-family="sans-serif" font-size="16" fill="#334155">192.168.10.0/24 &lt;-- R1 (1.1.1.1) == 10.0.0.0/30 OSPF Area 0 == R2 (2.2.2.2) --&gt; 192.168.20.0/24</text>')
    b['drawing']('b1', -750, 70, 680, 420, '<rect x="0" y="0" width="680" height="420" rx="16" fill="#dbeafe" fill-opacity="0.45" stroke="#3b82f6" stroke-width="2"/><text x="20" y="28" font-family="sans-serif" font-size="16" font-weight="bold" fill="#1e3a8a">Branch 1 | 192.168.10.0/24 | SW1 .3 | DHCP-SRV1 .2 | Printer .10</text>')
    b['drawing']('b2', 70, 70, 680, 420, '<rect x="0" y="0" width="680" height="420" rx="16" fill="#d1fae5" fill-opacity="0.45" stroke="#10b981" stroke-width="2"/><text x="20" y="28" font-family="sans-serif" font-size="16" font-weight="bold" fill="#065f46">Branch 2 | 192.168.20.0/24 | SW2 .3 | DHCP-SRV2 .2 | Printer .10</text>')

    return {
        'id': ident, 'number': 8, 'count': 20, 'chrCount': 6,
        'ptSource': 'OSPF/1.pkt + OSPF - 2/1.pkt + OSPF-test.txt',
        'title': 'شبكة فرعين بـ OSPF وخوادم DHCP وطابعات وهواتف',
        'en': 'Two-Branch OSPF with Dedicated DHCP Servers, Printers & Phones',
        'businessAr': 'مشروع Packet Tracer منقول إلى GNS3 — شبكة فرعين متكاملة بـ OSPF وخادمي DHCP',
        'description': 'راوتران (R1 بـ Router-ID 1.1.1.1 وR2 بـ 2.2.2.2) مرتبطان عبر 10.0.0.0/30 بـ OSPF Area 0، مع سويتشين (192.168.10.3 و192.168.20.3) وخادمي DHCP مستقلين (192.168.10.2 و192.168.20.2) وعشرة حواسيب وطابعتين وهاتفين.',
        'delta': 'نقل مشروع OSPF الكامل إلى GNS3 مع تشغيل خادمي DHCP مستقلين فعليين وإصلاح وصلة الربط بين الراوترين لتطابق عناوين 10.0.0.0/30.',
        'skills': ['GNS3', 'RouterOS 7', 'VPCS', 'OSPFv2 Area 0', 'Dedicated DHCP'],
        'hasDhcp': True, 'hasAcl': False, 'hasRouter': True,
        'departments': [
            {'ar': 'الفرع الأول (SW1)', 'site': 'Branch-1', 'vlan': 1, 'devices': ['PC1..PC5', 'Printer1', 'Phone1', 'DHCP-SRV1']},
            {'ar': 'الفرع الثاني (SW2)', 'site': 'Branch-2', 'vlan': 1, 'devices': ['PC6..PC10', 'Printer2', 'Phone2', 'DHCP-SRV2']},
        ],
        'workOrders': ['تهيئة R1 وR2 بـ OSPF Area 0 على 10.0.0.0/30 وإعلان شبكتي 192.168.10.0/24 و20.0/24.', 'تشغيل خادمي DHCP-SRV1 (.10.2) وDHCP-SRV2 (.20.2) بنطاقات .20–.69.', 'اختبار توزيع DHCP والاتصال بين الفرعين واختبار انقطاع وصلة R1-R2.'],
        'incident': 'في ملف Packet Tracer الأصلي كان الكابل على Serial0/0/0 بينما العناوين 10.0.0.1/30 على Gi0/1؛ تم توحيدها في GNS3 على ether2.',
        'policies': [{'site': 'WAN', 'source': '192.168.10.0/24', 'destination': '192.168.20.0/24', 'protocol': 'IPv4', 'ports': 'any', 'ingress': 'routed', 'egress': 'routed', 'decision': 'ALLOW', 'reason': 'تبادل كامل بين الفرعين عبر OSPF Area 0.'}],
        'tests': [
            {'task': 'جيرة OSPF Full وتبادل مساري الفرعين', 'command': '/routing ospf neighbor print detail without-paging\n/ip route print detail without-paging', 'expected': 'ظهور الجار بحالة Full وتعلم 192.168.20.0/24 على R1 و192.168.10.0/24 على R2.'},
            {'task': 'توزيع DHCP من الخادمين المستقلين والاتصال بين الفرعين', 'command': 'ip dhcp\nshow ip\nping 192.168.20.10 -c 3\nping 192.168.20.3 -c 3', 'expected': 'استلام عنوان من .10.20–69 أو .20.20–69 ونجاح Ping إلى طابعة وسويتش الفرع الآخر.'},
        ],
        'mappingNotes': [
            'خادما Packet Tracer `Server0` و`Server1` نُفذا كأجهزة CHR مخصصة (`DHCP-SRV1` و`DHCP-SRV2`) مع `ip-forward=no` لتوزيع DHCP فعليًا على الشبكتين.',
            'تم ضبط عنوان الإدارة على `br-lab` في SW1 (.10.3) وSW2 (.20.3) مع البوابة الافتراضية، كما في `OSPF-test.txt`.',
            'تم توحيد وصلة 10.0.0.0/30 بين R1 وR2 على `ether2` لإصلاح عدم تطابق المنفذ في الملف الأصلي.',
        ],
        'packetWalk': '# مسار الحزمة بين الفرعين\n\n- يحصل PC1 على عنوان ضمن 192.168.10.20–69 من DHCP-SRV1 (192.168.10.2) مع البوابة 192.168.10.1.\n- عند Ping إلى Printer2 (192.168.20.10)، يمرر R1 الحزمة عبر وصلة 10.0.0.0/30 وفق جدول OSPF إلى R2 ثم عبر SW2 إلى الطابعة.',
        'builder': b, 'scene': (1750, 1050),
    }


def generate_project(spec):
    ident = spec['id']
    folder = SITE / 'assets' / ('network-' + ident)
    folder.mkdir(parents=True, exist_ok=True)
    b = spec['builder']
    sw, sh = spec['scene']
    topology = {
        'project_id': uid(ident + '/project'),
        'name': ident + '-gns3',
        'type': 'topology',
        'revision': 9,
        'version': '2.2.61',
        'auto_start': False,
        'auto_close': True,
        'auto_open': False,
        'scene_width': sw,
        'scene_height': sh,
        'zoom': 85,
        'show_interface_labels': True,
        'topology': {
            'nodes': b['nodes'],
            'links': b['links'],
            'drawings': b['drawings'],
            'computes': [],
        },
    }
    configs = b['configs']
    source_sha = hashlib.sha256(json.dumps({'topology': topology, 'configs': configs, 'linux': []}, sort_keys=True).encode()).hexdigest()

    verification = {'passed': False, 'basicChecksPassed': False, 'checks': [], 'sourceSha256': source_sha, 'scope': 'GNS3 source prepared; run runtime suite to verify.'}
    if (folder / 'verification.json').exists():
        prev = json.loads((folder / 'verification.json').read_text())
        if prev.get('sourceSha256') == source_sha:
            verification = prev

    capture = {}
    if (folder / 'capture.json').exists():
        capture = json.loads((folder / 'capture.json').read_text())
    actual = (
        (folder / 'shot1.png').is_file()
        and capture.get('sourceSha256') == source_sha
        and capture.get('kind') == 'actual-application-window'
        and capture.get('renderedNodeCount') == spec['count']
        and capture.get('visibleSceneSamples', 0) >= 10
    )

    warning = 'محاكاة IPv4 معزولة منقولة من تصميمي في Packet Tracer إلى GNS3 (RouterOS 7 / VPCS). لا اتصال بالإنترنت الحقيقي. اختبرها على نسخة خاصة بعد تشغيل CHR وتطبيق الإعدادات.'
    notes = [
        f'هذا مشروع GNS3 حقيقي بأجهزة وروابط فعلية، أُعيد بناؤه من مشروعي الأصلي في Packet Tracer ({spec["ptSource"]}).',
        'الأجهزة الشبكية تعمل بـ MikroTik CHR (RouterOS 7.20.4) والحواسيب بـ VPCS دون استخدام أي صور أو أوامر Cisco في التشغيل.',
        'أوامر التشغيل النظيفة مفصولة في configs/؛ عرّف LabPassword محليًا قبل لصق ملفات .rsc عبر Serial Console.',
        warning,
    ]
    sources = [
        {'title': 'مقابلة تصميم Packet Tracer مع GNS3', 'url': f'assets/network-{ident}/CISCO-MAPPING.md', 'kind': 'توثيق النقل من Packet Tracer', 'decision': f'أُعيد بناء الشبكة من {spec["ptSource"]} إلى GNS3 بواجهات MikroTik CHR وVPCS.'},
        {'title': 'MikroTik — RouterOS 7 Documentation', 'url': 'https://help.mikrotik.com/docs/spaces/ROS/pages/328206/OSPF', 'kind': 'مرجع رسمي', 'decision': 'اعتماد صياغة RouterOS 7 الأصلية للتوجيه وDHCP وBridge VLAN Filtering والجدار الناري.'},
        {'title': 'MikroTik — Cloud Hosted Router', 'url': 'https://help.mikrotik.com/docs/spaces/ROS/pages/18350234/Cloud+Hosted+Router+CHR', 'kind': 'مرجع رسمي', 'decision': 'تُحمّل صورة CHR محليًا عبر prepare-image.py ولا تُوزّع داخل أرشيف الموقع.'},
    ]
    guides = [build_guide(d['name'], configs[d['name']], d['kind']) for d in b['devices']]

    p = {
        'id': ident,
        'number': spec['number'],
        'platform': 'gns3',
        'labType': 'pt-gns3',
        'enterprise': True,
        'count': spec['count'],
        'title': spec['title'],
        'en': spec['en'],
        'businessAr': spec['businessAr'],
        'description': spec['description'],
        'delta': spec['delta'],
        'skills': spec['skills'],
        'hasDhcp': spec['hasDhcp'],
        'hasAcl': spec['hasAcl'],
        'hasRouter': spec['hasRouter'],
        'assetPath': 'assets/network-' + ident,
        'downloadPath': f'assets/enterprise-networks/{ident}.zip',
        'imageName': 'shot1.png' if actual else 'shot1.svg',
        'imageWidth': capture.get('width', 2400) if actual else sw,
        'imageHeight': capture.get('height', 1800) if actual else sh,
        'equipment': {'phones': 0, 'printers': 0, 'cameras': 0, 'nvr': 0},
        'linuxCount': 0,
        'ramGiB': round(spec['chrCount'] * 0.25, 2),
        'chrCount': spec['chrCount'],
        'vpcsCount': spec['count'] - spec['chrCount'],
        'layout': ident,
        'limits': warning,
        'commandNotes': notes + REFERENCE_NOTES,
        'commandReference': REFERENCE,
        'commandGuides': guides,
        'sourceSha256': source_sha,
        'devices': b['devices'],
        'configs': [{'name': d['name'], 'commands': configs[d['name']]} for d in b['devices']],
        'verification': verification,
        'addresses': b['addresses'],
        'wiring': b['wiring'],
        'tests': spec['tests'],
        'sources': sources,
        'departments': spec['departments'],
        'workOrders': spec['workOrders'],
        'incident': spec['incident'],
        'policies': spec['policies'],
    }

    readme = (
        f"# {spec['number']:02d} — {p['title']}\n\n"
        f"{p['description']}\n\n"
        "## متطلبات التشغيل\n\n"
        "- GNS3 GUI وServer بإصدار متوافق مع 2.2.61، وQEMU وVPCS وuBridge.\n"
        f"- صورة MikroTik CHR 7.20.4 في `~/GNS3/images/QEMU/`; شغّل `prepare-image.py` إن لم تكن موجودة.\n"
        f"- {spec['chrCount']} جهاز CHR بذاكرة 256 MiB لكل جهاز ({p['ramGiB']} GiB إجمالًا) و{p['vpcsCount']} جهاز VPCS.\n\n"
        "## الفتح والتطبيق\n\n"
        f"- استخرج الحزمة، ثم شغّل `python3 prepare-project.py --destination ~/GNS3/projects/enterprise-labs-v3/{ident}`.\n"
        f"- افتح `{ident}.gns3` في GNS3، وابدأ أجهزة CHR أولًا، وعرّف `LabPassword` (16+ حرفًا) ثم طبّق ملف `.rsc` لكل جهاز عبر Console مرة واحدة.\n"
        "- شغّل أجهزة VPCS؛ للأجهزة المضبوطة على DHCP نفّذ `ip dhcp` ثم `save` إذا لزم.\n\n"
        "```routeros\n:global LabPassword \"YOUR_OWN_16_PLUS_CHARACTER_PASSWORD\"\n```\n\n"
        "## خطة الربط\n\n```text\n" + '\n'.join(b['wiring']) + "\n```\n\n"
        "## ملاحظات التنفيذ\n\n" + '\n'.join('- ' + n for n in notes) + "\n"
    )
    runbook = (
        "# التشخيص والتسليم\n\n"
        "- افحص وصلات الأجهزة والمنافذ، ثم `show ip` على VPCS و`/ip address print` على CHR.\n"
        f"- {spec['incident']}\n\n"
        "## اختبارات القبول المتوقعة\n\n"
        + '\n\n'.join(f"### {t['task']}\n```text\n{t['command']}\n```\n{t['expected']}" for t in spec['tests']) + '\n'
    )
    source_doc = (
        "# مصادر إعادة بناء الشبكة وحدود الأدلة\n\n"
        + '\n\n'.join(f"## {s['title']}\n\n{s['kind']}\n\n{s['decision']}\n\n" + (s['url'] if s['url'].startswith('https://') else '`CISCO-MAPPING.md`') for s in sources) + '\n'
    )
    mapping = "# المقابلة بين Packet Tracer وGNS3\n\n" + '\n'.join('- ' + m for m in spec['mappingNotes']) + '\n'
    p['documents'] = {
        k: document_blocks(v)
        for k, v in {'implementation': readme, 'sources': source_doc, 'operations': runbook, 'packet': spec['packetWalk']}.items()
    }

    save_json(folder / f'{ident}.gns3', topology)
    for d in b['devices']:
        save_text(folder / d['file'], configs[d['name']])
    for fn, content in [
        ('README.md', readme),
        ('RUNBOOK.md', runbook),
        ('SOURCES.md', source_doc),
        ('PACKET-WALK.md', spec['packetWalk']),
        ('CISCO-MAPPING.md', mapping),
        ('commands-guide.txt', render_text(p['title'], guides)),
        ('commands.txt', '\n\n'.join(f'===== {n} =====\n{c}' for n, c in configs.items())),
        ('wiring.txt', '\n'.join(b['wiring']) + '\n'),
    ]:
        save_text(folder / fn, content)
    save_json(folder / 'project-spec.json', {'id': ident, 'platform': 'gns3', 'labType': 'pt-gns3', 'count': spec['count'], 'linux': [], 'sourceSha256': source_sha})
    save_json(folder / 'verification.json', verification)
    save_json(folder / 'acceptance-tests.json', spec['tests'])
    save_json(folder / 'project.json', p)

    with (folder / 'addresses.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['device', 'interface', 'address', 'vlan'])
        w.writeheader()
        w.writerows(b['addresses'])
    with (folder / 'results-template.csv').open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['test', 'actual_result', 'status', 'evidence', 'notes'])
        w.writerows((i, '', '', '', '') for i in range(1, len(spec['tests']) + 1))

    shutil.copyfile(SITE / 'tools/prepare-pt-project.py', folder / 'prepare-project.py')
    shutil.copyfile(SITE / 'tools/prepare-network-image.py', folder / 'prepare-image.py')

    if actual:
        if (folder / 'shot1.svg').exists():
            (folder / 'shot1.svg').unlink()
    else:
        ox, oy = -sw // 2, -sh // 2
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{ox} {oy} {sw} {sh}"><rect x="{ox}" y="{oy}" width="{sw}" height="{sh}" fill="#f8fafc"/>'
        for d in b['drawings']:
            svg += f'<g transform="translate({d["x"]} {d["y"]})">' + d['svg'].split('>', 1)[1].rsplit('</svg>', 1)[0] + '</g>'
        names = {n['node_id']: n for n in b['nodes']}
        for link in b['links']:
            na, nb = [names[e['node_id']] for e in link['nodes']]
            svg += f'<path d="M{na["x"]} {na["y"]} L{nb["x"]} {nb["y"]}" stroke="#475569" stroke-width="2.5"/>'
        for n in b['nodes']:
            svg += f'<rect x="{n["x"]-34}" y="{n["y"]-18}" width="68" height="36" rx="7" fill="#fff" stroke="#334155"/><text x="{n["x"]}" y="{n["y"]+5}" font-family="sans-serif" font-size="13" text-anchor="middle">{esc(n["name"])}</text>'
        svg += '</svg>\n'
        save_text(folder / 'shot1.svg', svg)

    ROOT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(SITE / p['downloadPath'], 'w', zipfile.ZIP_DEFLATED) as z:
        for path in sorted(folder.rglob('*')):
            if path.is_file():
                z.write(path, ident + '/' + str(path.relative_to(folder)))
    return p


def cards(entries):
    result = []
    # Display e01..e08 in ascending progression (1..8) and e13-campus-ospf as 9.
    ordered = sorted(entries, key=lambda p: (p['number'] == 13, p['number']))
    for rank, p in enumerate(ordered, 1):
        path = p['assetPath']
        image_name = p['imageName']
        image_alt = ('لقطة فعلية من GNS3 — أجهزة متوقفة — ' if image_name == 'shot1.png' else 'مخطط تصميم — ') + p['title']
        image_note = 'لقطة فعلية من GNS3 والأجهزة متوقفة؛ فتح المخطط لا يثبت نجاح الاختبارات. انقر للتكبير.' if image_name == 'shot1.png' else 'مخطط تصميم فاتح؛ التقطت لقطة GNS3 بعد التحقق. انقر للتكبير.'
        campus = p.get('labType') == 'campus-ospf'
        chr_count = p.get('chrCount', 0)
        vpcs_count = p.get('vpcsCount', p['count'] - chr_count)
        platform_meta = f'{chr_count} CHR / {vpcs_count} VPCS'
        badges = ''.join('<span class="tag">' + esc(d['ar']) + '</span>' for d in p.get('departments', []))
        checks = p.get('verification', {}).get('checks', [])
        state = f'نجح {len(checks)} فحصًا أساسيًا · تم التحقق داخل GNS3' if p.get('verification', {}).get('basicChecksPassed') else 'إعدادات GNS3 جاهزة · بانتظار تشغيل التحقق'
        shots = esc(json.dumps([{'src': path + '/' + image_name, 'alt': image_alt}], ensure_ascii=False))
        tags = ''.join('<span class="tag" dir="ltr" data-no-translate>' + esc(t) + '</span>' for t in p['skills'])
        result.append(f'''      <article class="card network-card enterprise-card" data-network-count="{p['count']}" data-network-display-number="{rank}" data-network-platform="gns3" data-network-kind="{p.get('labType', 'pt-gns3')}" data-network-language lang="ar" dir="rtl" id="enterprise-{p['number']:02d}" aria-labelledby="enterprise-title-{p['number']}">
        <div class="top"><div class="icon network-step" aria-hidden="true" data-no-translate>{rank}</div><div><h3 id="enterprise-title-{p['number']}">{esc(p['title'])}</h3><div class="sub">{esc(p['businessAr'])}</div></div></div>
        <p>{esc(p['description'])}</p>
        <div class="network-role-badges">{badges}</div>
        <div class="card-slider network-gallery"><button type="button" class="card-slider-btn card-slider-prev" aria-label="الصورة السابقة" hidden>❯</button><img src="{path}/{image_name}" alt="{esc(image_alt)}" class="card-slider-img" loading="lazy" data-shots='{shots}' width="{p['imageWidth']}" height="{p['imageHeight']}"><button type="button" class="card-slider-btn card-slider-next" aria-label="الصورة التالية" hidden>❮</button><div class="card-slider-counter" dir="ltr" hidden>1 / 1</div></div>
        <p class="network-image-note">{image_note}</p>
        <div class="network-meta"><span>{p['count']} جهازًا · {platform_meta}</span><span>{state}</span></div>
        <p class="network-delta"><strong>التنفيذ في GNS3:</strong> {esc(p['delta'])}</p>
        <div class="tags">{tags}</div>
        <div class="network-actions"><a class="btn btn-p" href="{path}/commands-guide.txt" data-network-open="{p['id']}">التصميم والصلاحيات والأوامر</a><a class="btn btn-o" href="{p['downloadPath']}" download>تحميل مشروع GNS3</a></div>
        <div class="network-media-links"><a class="link" href="{path}/{image_name}" target="_blank" rel="noopener">فتح الصورة الأصلية</a><a class="link" href="{path}/README.md" data-network-document="implementation" data-project="{p['id']}" target="_blank" rel="noopener">دليل التنفيذ</a><a class="link" href="{path}/SOURCES.md" data-network-document="sources" data-project="{p['id']}" target="_blank" rel="noopener">المراجع وقرارات التصميم</a><a class="link" href="{path}/RUNBOOK.md" data-network-document="operations" data-project="{p['id']}" target="_blank" rel="noopener">التشخيص والتسليم</a></div>
      </article>''')
    return f'''      <!-- ENTERPRISE NETWORKS START (generated) -->
      <div class="subgroup subgroup-enterprise" id="enterprise-networks" lang="ar" dir="rtl"><h3>🌐 مشاريع الشبكات</h3><span class="cnt">{len(entries)} مشاريع شبكات</span></div>

''' + '\n'.join(result) + '\n      <!-- ENTERPRISE NETWORKS END -->\n'


def update_page(source, entries):
    start = '      <!-- ENTERPRISE NETWORKS START (generated) -->'
    end = '      <!-- ENTERPRISE NETWORKS END -->\n'
    block = cards(entries)
    a = source.index(start)
    b = source.index(end, a) + len(end)
    source = source[:a] + block + source[b:]
    return source


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    builders = [
        build_e01_office_dhcp,
        build_e02_vlan_isolation,
        build_e03_intervlan_sales_hr,
        build_e04_office_dhcp_large,
        build_e05_two_network_routing,
        build_e06_business_secure_acl,
        build_e07_ospf_two_routers,
        build_e08_ospf_two_branches,
    ]
    entries = [generate_project(fn()) for fn in builders]
    # Keep existing network-e13-campus-ospf untouched!
    campus = json.loads((SITE / 'assets/network-e13-campus-ospf/project.json').read_text())
    entries.append(campus)

    save_json(ROOT / 'manifest.json', entries)
    runtime_agg = {p['id']: p['verification'] for p in entries}
    save_json(ROOT / 'runtime-verification.json', runtime_agg)

    summaries = [
        {k: p[k] for k in ('id', 'number', 'title', 'assetPath', 'downloadPath', 'enterprise', 'count')}
        | {'detailedDataPath': p['assetPath'] + '/project.json'}
        for p in entries
    ]
    save_text(
        SITE / 'enterprise-data.js',
        '// Lightweight index; per-project details load only when requested.\nwindow.ENTERPRISE_NETWORK_PROJECTS = '
        + json.dumps(summaries, ensure_ascii=False) + ';\n',
    )

    index_path = SITE / 'index.html'
    index_path.write_text(update_page(index_path.read_text(), entries), encoding='utf-8')
    print('Built 8 PT->GNS3 projects + kept e13-campus-ospf. Total:', len(entries))
    for p in entries:
        print(f"  {p['id']}: {p['count']} nodes ({p.get('chrCount', 4)} CHR)")


if __name__ == '__main__':
    main()
