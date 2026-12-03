#!/usr/bin/env python3
"""Structural/source checks, NOT runtime or production/security certification."""
import ast
import csv
from collections import Counter,defaultdict
import hashlib
import importlib.util
import ipaddress
import json
from pathlib import Path
import subprocess
import sys
import unittest
import zipfile

SITE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(SITE/'tools'))
from enterprise_services import MODBUS_SERVER, MODBUS_CLIENT
ROOT=SITE/'assets/enterprise-networks'
ALL_PROJECTS=json.loads((ROOT/'manifest.json').read_text())
# Keep the twelve GNS3 source/equipment/hash checks unchanged in scope.
# The reconstructed GNS3 campus lab has its own strict topology/config/runtime tests.
PROJECTS=[p for p in ALL_PROJECTS if p.get('labType')!='campus-ospf']

class EnterpriseSources(unittest.TestCase):
    def test_progression_and_preservation(self):
        self.assertEqual([p['count'] for p in PROJECTS],[46,59,75,88,99,106,127,143,159,188,199,220])
        self.assertEqual(len(json.loads((SITE/'assets/network-projects/manifest.json').read_text())),10)
        page=(SITE/'index.html').read_text()
        self.assertNotIn('id="network-projects"',page)
        self.assertNotIn('أرشيف الأساسيات',page)
        self.assertNotIn('من احتياج الشركة إلى تصميم وتشغيل وتسليم',page)
        self.assertNotIn('المجموعة القديمة: الأساسيات',page)
        self.assertNotIn('<script src="network-data.js"></script>',page)
        from html.parser import HTMLParser
        class Counts(HTMLParser):
            values=[]
            ranks=[]
            def handle_starttag(self,tag,attrs):
                attrs=dict(attrs)
                if 'data-network-count' in attrs:self.values.append(int(attrs['data-network-count']))
                if 'data-network-display-number' in attrs:self.ranks.append(int(attrs['data-network-display-number']))
        counts=Counts();counts.feed(page)
        self.assertEqual(len(ALL_PROJECTS),13)
        self.assertEqual(counts.ranks,list(range(1,14)))
        self.assertEqual(counts.values,sorted((p['count'] for p in ALL_PROJECTS),reverse=True))
        self.assertEqual(page.count('class="card network-card enterprise-card"'),13)
        self.assertEqual(page.count('<script src="enterprise-data.js"></script>'),1)

    def test_real_links_unique_ports_and_connected_graph(self):
        for p in PROJECTS:
            topology=json.loads((SITE/p['assetPath']/(p['id']+'.gns3')).read_text())['topology']
            nodes={n['node_id']:n for n in topology['nodes']};ports=set();graph=defaultdict(set)
            self.assertEqual(len(nodes),p['count'])
            for link in topology['links']:
                self.assertEqual(len(link['nodes']),2)
                a,b=link['nodes']
                for end in (a,b):
                    key=(end['node_id'],end['adapter_number'],end['port_number'])
                    self.assertNotIn(key,ports);ports.add(key)
                    node=nodes[end['node_id']]
                    self.assertLess(end['adapter_number'],1 if node['node_type']=='vpcs' else node['properties']['adapters'])
                graph[a['node_id']].add(b['node_id']);graph[b['node_id']].add(a['node_id'])
            seen=set();stack=[next(iter(nodes))]
            while stack:
                n=stack.pop()
                if n not in seen:seen.add(n);stack.extend(graph[n]-seen)
            self.assertEqual(seen,set(nodes),p['id'])
            self.assertEqual(len(topology['links']),len(nodes)-1) # deliberate tree + VPN overlay

    def test_department_devices_and_nonidentical_network_structures(self):
        self.assertEqual(len({p['layout'] for p in PROJECTS}),12)
        for p in PROJECTS:
            spec=json.loads((SITE/p['assetPath']/'project-spec.json').read_text())
            self.assertTrue({20,21,22,23,24,99}.issubset({d['vlan'] for d in p['departments'] if d['site']=='HQ'}))
            roles={d['role'] for d in p['devices']}
            self.assertTrue({'PRINTER','SIP-PHONE','PBX'}.issubset(roles))
            self.assertTrue(p['workOrders'])
            self.assertIn('job-hold-until-default=indefinite',(SITE/p['assetPath']/'services/HQ-PRINTER.sh').read_text())
            self.assertIn('REGISTER',(SITE/p['assetPath']/'services/HQ-SIP-PHONE.sh').read_text())
            self.assertFalse(p['verification'].get('basicChecksPassed',False),'Do not inherit previous revision runtime passes')
        floors=PROJECTS[1];self.assertEqual(sum('-DIST' in d['name'] for d in floors['devices']),2)
        for number,zone in ((6,30),(8,70),(9,80)):
            p=PROJECTS[number-1];fw=next(c['commands'] for c in p['configs'] if c['name']=='HQ-FW')
            self.assertIn(f'vlan-id={zone} interface=ether3',fw)
            self.assertIn('vlan-id=98 interface=ether3',fw)

    def test_real_office_equipment_at_every_site(self):
        for p in PROJECTS:
            folder=SITE/p['assetPath'];spec=json.loads((folder/'project-spec.json').read_text());guests=spec['linux']
            self.assertEqual(p['equipment']['nvr'],1)
            self.assertTrue((folder/'EQUIPMENT.md').exists())
            for site in spec['sitePlan']:
                devices=[d for d in guests if d['name'].startswith(site['name']+'-')]
                self.assertGreaterEqual(sum(d['role']=='SIP-PHONE' for d in devices),3,p['id'])
                self.assertGreaterEqual(sum(d['role'] in ('PRINTER','LABEL-PRINTER') for d in devices),2,p['id'])
                self.assertGreaterEqual(sum(d['role']=='CAMERA' for d in devices),2,p['id'])
                for department in [10,20,21,22,23,24,99]:
                    if department in site['vlans'] and (site['number']==1 or department in (10,24,99)):
                        self.assertTrue(any(d['role']=='SIP-PHONE' and d.get('placementVlan')==department for d in devices),(p['id'],site['name'],department))
            extensions=[d['extension'] for d in guests if d['role']=='SIP-PHONE']
            self.assertEqual(len(extensions),len(set(extensions)))
            camera=(folder/'services/HQ-CAMERA-ENTRY.sh').read_text();nvr=(folder/'services/HQ-NVR.sh').read_text()
            self.assertIn('multipart/x-mixed-replace',camera);self.assertIn('10.1.57.20 tcp dport 8080 accept',camera)
            self.assertIn('snapshot-collector-not-security-video-recorder',nvr)
            fw=next(c['commands'] for c in p['configs'] if c['name']=='HQ-FW')
            self.assertIn('dst-address=10.1.57.0/24 protocol=tcp dst-port=8080',fw)
            self.assertIn('in-interface=vlan57 out-interface-list=WAN action=drop',fw)

    def test_offline_locales_cover_catalog(self):
        root=SITE/'assets/network-locales'
        catalog=set(json.loads((root/'catalog.json').read_text()))
        languages=json.loads((root/'languages.json').read_text())
        self.assertEqual(len(languages),48)
        for language in languages:
            data=json.loads((root/(language['code']+'.json')).read_text())
            self.assertTrue(catalog.issubset(data['strings']),language['code'])
            self.assertTrue(all(isinstance(data['strings'][text],str) and data['strings'][text].strip() for text in catalog))
            self.assertEqual(data['method'],'machine-translation-public-text-only')
        self.assertNotIn('translate.googleapis.com',(SITE/'network-i18n.js').read_text())
        self.assertNotIn('translate.googleapis.com',(SITE/'network-guide.js').read_text())

    def test_installed_gns3_schema(self):
        try:
            import jsonschema
            from gns3server.schemas.topology import TOPOLOGY_SCHEMA
        except ImportError:self.skipTest('Install gns3server and jsonschema for schema validation')
        for p in PROJECTS:
            topology=json.loads((SITE/p['assetPath']/(p['id']+'.gns3')).read_text())
            jsonschema.validate(topology,TOPOLOGY_SCHEMA)

    def test_no_cisco_and_real_device_roles(self):
        for p in PROJECTS:
            self.assertFalse(p['verification']['passed'])
            self.assertEqual(p['verification']['sourceSha256'],p['sourceSha256'])
            names={d['name'] for d in p['devices']}
            spec=json.loads((SITE/p['assetPath']/'project-spec.json').read_text())
            for site in spec['sitePlan']:
                for suffix in ('EDGE','FW','CORE'):self.assertIn(site['name']+'-'+suffix,names)
            for c in p['configs']:
                self.assertNotIn('configure terminal',c['commands'])
                self.assertNotIn('enable secret',c['commands'])
                self.assertNotIn('switchport',c['commands'])
                if c['name'].endswith('-FW'):
                    self.assertIn('INPUT default deny',c['commands']);self.assertIn('FORWARD default deny',c['commands'])
                    self.assertLess(c['commands'].index('GUEST internal deny'),c['commands'].index('Permitted zones to simulated WAN'))

    def test_access_capacity_ip_and_dhcp(self):
        for p in PROJECTS:
            topo=json.loads((SITE/p['assetPath']/(p['id']+'.gns3')).read_text())['topology']
            for node in topo['nodes']:
                if node['node_type']=='qemu' and '-ACC' in node['name']:self.assertLessEqual(node['properties']['adapters'],17)
            ips=[]
            for a in p['addresses']:
                if not a['address'].startswith('DHCP'):ips.append(str(ipaddress.ip_interface(a['address']).ip))
            self.assertEqual(len(ips),len(set(ips)),p['id'])
            groups=Counter((a['address'].split('.')[1],a['vlan']) for a in p['addresses'] if a['address'].startswith('DHCP'))
            self.assertLessEqual(max(groups.values()),150)
            if p['number']==2:
                spec=json.loads((SITE/p['assetPath']/'project-spec.json').read_text())
                self.assertGreaterEqual(spec['sitePlan'][0]['switchCount'],3)

    def test_bundle_has_sources_not_disks_secrets_or_stale_proof(self):
        for p in PROJECTS:
            with zipfile.ZipFile(SITE/p['downloadPath']) as archive:
                files=archive.namelist()
                for required in ['README.md','RUNBOOK.md','PACKET-WALK.md','SOURCES.md','project.json','addresses.csv','wiring.txt','access-matrix.csv','commands-guide.txt','results-template.csv','prepare-project.py','project-spec.json']:
                    self.assertIn(p['id']+'/'+required,files)
                self.assertEqual(sum(name.endswith(('/shot1.svg','/shot1.png')) for name in files),1)
                self.assertIn(p['id']+'/'+p['imageName'],files)
                for name in files:
                    self.assertNotIn('topology.svg',name)
                    self.assertFalse(name.endswith(('.img','.qcow2','.iso','.lab-password')))
                self.assertFalse(json.loads(archive.read(p['id']+'/verification.json'))['passed'])
            for d in p['devices']:self.assertTrue((SITE/p['assetPath']/d['file']).exists())

    def test_linux_scripts_and_python_helpers_parse(self):
        ast.parse(MODBUS_SERVER);ast.parse(MODBUS_CLIENT)
        for p in PROJECTS:
            for d in p['devices']:
                if d['kind']=='linux':
                    result=subprocess.run(['bash','-n',str(SITE/p['assetPath']/d['file'])],capture_output=True,text=True)
                    self.assertEqual(result.returncode,0,result.stderr)
            ast.parse((SITE/p['assetPath']/'prepare-project.py').read_text())
            topology=json.loads((SITE/p['assetPath']/(p['id']+'.gns3')).read_text())
            for node in topology['topology']['nodes']:
                if node['properties'].get('hda_disk_image')=='enterprise-ubuntu24-business-v2.qcow2':
                    self.assertEqual(node['properties']['on_close'],'shutdown_signal')
                    self.assertIn('mac_address',node['properties'])

    def test_source_hash_and_current_screenshot_evidence(self):
        for p in PROJECTS:
            folder=SITE/p['assetPath']
            topology=json.loads((folder/(p['id']+'.gns3')).read_text())
            linux=json.loads((folder/'project-spec.json').read_text())['linux']
            configs={c['name']:c['commands'] for c in p['configs']}
            digest=hashlib.sha256(json.dumps({'topology':topology,'configs':configs,'linux':linux},sort_keys=True).encode()).hexdigest()
            self.assertEqual(digest,p['sourceSha256'])
            if p['imageName']=='shot1.png':
                capture=json.loads((folder/'capture.json').read_text())
                self.assertEqual(capture['sourceSha256'],digest)
                self.assertEqual(capture['kind'],'actual-application-window')
                self.assertEqual(capture['deviceState'],'stopped')
                self.assertEqual(capture['renderedNodeCount'],p['count'])
                self.assertGreaterEqual(capture['visibleSceneSamples'],10)
                self.assertEqual((folder/'shot1.png').read_bytes()[:8],b'\x89PNG\r\n\x1a\n')
                self.assertFalse((folder/'shot1.svg').exists())

    def test_policy_matrix_packet_walk_and_partial_evidence(self):
        for p in PROJECTS:
            folder=SITE/p['assetPath']
            matrix=json.loads((folder/'access-matrix.json').read_text())
            self.assertEqual(matrix,p['policies'])
            self.assertEqual(list(csv.DictReader((folder/'access-matrix.csv').read_text().splitlines())),matrix)
            self.assertEqual({r['decision'] for r in matrix},{'ALLOW','DENY'})
            self.assertEqual({r['chain'] for r in matrix},{'forward'})
            self.assertTrue(all('ingress' in r and 'egress' in r for r in matrix))
            walk=(folder/'PACKET-WALK.md').read_text()
            for term in ('DHCP','ARP','NAT','input','forward'):self.assertIn(term,walk)
            proof=p['verification']
            if proof.get('basicChecksPassed'):
                self.assertTrue(proof['checks'])
                self.assertTrue(all(c['passed'] for c in proof['checks']))
                self.assertFalse(proof['passed'])
                self.assertTrue(proof['notVerified'])

    def test_preparation_refuses_public_paths_and_existing_work(self):
        import tempfile
        module_spec=importlib.util.spec_from_file_location('prepare_enterprise',SITE/'tools/prepare-enterprise-project.py')
        helper=importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(helper)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/'source';source.mkdir()
            for destination in (source/'private',root/'assets'/'private'):
                with self.assertRaises(SystemExit):helper.prepare(source,destination,root/'images')
                self.assertFalse(destination.exists())
            existing=root/'work';existing.mkdir();sentinel=existing/'keep.txt';sentinel.write_text('keep existing disk/project')
            with self.assertRaises(SystemExit):helper.prepare(source,existing,root/'images')
            self.assertEqual(sentinel.read_text(),'keep existing disk/project')

    def test_explicit_limits_research_and_empty_results(self):
        research=(ROOT/'RESEARCH.md').read_text()
        self.assertIn('403',research);self.assertIn('Telegram',research)
        for p in PROJECTS:
            self.assertGreaterEqual(len(p['sources']),3);self.assertTrue(p['limits'])
            self.assertTrue(all(s['url'].startswith('https://') for s in p['sources']))
            self.assertGreaterEqual(len(p['tests']),7)
            results=(SITE/p['assetPath']/'results-template.csv').read_text()
            self.assertNotIn('passed,true',results)

if __name__=='__main__':unittest.main()
