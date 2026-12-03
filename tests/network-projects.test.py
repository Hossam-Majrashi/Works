#!/usr/bin/env python3
"""Structural checks (not a claim of RouterOS runtime or security validation)."""
from pathlib import Path
import json
import hashlib
import unittest
import zipfile
from html.parser import HTMLParser

SITE=Path(__file__).resolve().parents[1]
ROOT=SITE/'assets/network-projects'

class Page(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.local=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if 'id' in attrs:self.ids.append(attrs['id'])
        for key in ('href','src'):
            val=attrs.get(key,'')
            if val.startswith('assets/network-'):self.local.append(val)

class NetworkProjects(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.projects=json.loads((ROOT/'manifest.json').read_text())
    def test_ten_progressive_projects(self):
        self.assertEqual(len(self.projects),10)
        self.assertEqual([p['count'] for p in self.projects],[3,4,5,6,7,8,10,12,14,16])
        self.assertEqual([p['number'] for p in self.projects],list(range(1,11)))
    def test_connected_topologies_and_real_port_assignments(self):
        for p in self.projects:
            with self.subTest(project=p['id']):
                topo=json.loads((SITE/p['assetPath']/(p['id']+'.gns3')).read_text())['topology']
                nodes={n['node_id']:n for n in topo['nodes']}
                self.assertEqual(len(nodes),p['count']);used=set();graph={k:set() for k in nodes}
                for link in topo['links']:
                    self.assertEqual(len(link['nodes']),2)
                    a,b=link['nodes'];graph[a['node_id']].add(b['node_id']);graph[b['node_id']].add(a['node_id'])
                    for e in link['nodes']:
                        n=nodes[e['node_id']];port=e['adapter_number']
                        self.assertEqual(e['port_number'],0)
                        self.assertTrue(0<=port<(1 if n['node_type']=='vpcs' else 8))
                        key=(e['node_id'],port);self.assertNotIn(key,used);used.add(key)
                reached=set();todo=[next(iter(nodes))]
                while todo:
                    key=todo.pop()
                    if key in reached:continue
                    reached.add(key);todo.extend(graph[key]-reached)
                self.assertEqual(len(reached),len(nodes))
                self.assertEqual({n['node_type'] for n in nodes.values()},{'qemu','vpcs'})
                for node in nodes.values():
                    if node['node_type']=='qemu':self.assertEqual(node['properties']['hda_disk_image'],'chr-7.20.4.img')
    def test_all_device_configs_and_safe_source_bundles(self):
        for p in self.projects:
            with self.subTest(project=p['id']):
                folder=SITE/p['assetPath']
                for d in p['devices']:self.assertTrue((folder/d['file']).is_file())
                for c in p['configs']:
                    self.assertNotIn('private-key=',c['commands'])
                    self.assertNotIn('password="',c['commands'])
                    if c['name'].endswith('-vpn-peers'):self.assertIn('$PeerPublicKey',c['commands'])
                    elif c['name'].find('-SW')>=0 or c['name'].endswith('-R1') or c['name']=='LAB-ISP':
                        self.assertIn('$LabPassword',c['commands'])
                with zipfile.ZipFile(ROOT/(p['id']+'.zip')) as z:
                    self.assertIsNone(z.testzip())
                    self.assertIn(p['id']+'/'+p['id']+'.gns3',z.namelist())
                    self.assertIn(p['id']+'/README.md',z.namelist())
                    self.assertFalse(any(n.endswith(('.img','.qcow2','.backup')) for n in z.namelist()))
    def test_page_links_ids_and_placement(self):
        text=(SITE/'index.html').read_text();page=Page();page.feed(text)
        self.assertEqual(len(page.ids),len(set(page.ids)))
        self.assertNotIn('id="network-projects"',text)
        self.assertLess(text.index('id="project-itsc"'),text.index('id="enterprise-networks"'))
        self.assertLess(text.index('id="enterprise-networks"'),text.index('data-i18n="grp_personal"'))
        for p in page.local:self.assertTrue((SITE/p).is_file(),p)
        for i in range(1,11):self.assertNotIn(f'network-{i:02d}',page.ids)
    def test_runtime_records_match_current_source(self):
        total=0
        for p in self.projects:
            proof=p['verification']
            self.assertTrue(proof and proof['passed'],p['id'])
            digest=hashlib.sha256(json.dumps({k:p[k] for k in ('configs','wiring','addresses')},ensure_ascii=False,sort_keys=True).encode()).hexdigest()
            self.assertEqual(proof['sourceSha256'],digest)
            self.assertTrue(all(c['passed'] for c in proof['checks']))
            total+=len(proof['checks'])
        self.assertEqual(total,51)
    def test_application_screenshots_are_packaged(self):
        for p in self.projects:
            shot=SITE/p['assetPath']/'shot1.png'
            self.assertFalse((SITE/p['assetPath']/'topology.svg').exists())
            self.assertEqual(shot.read_bytes()[:8],b'\x89PNG\r\n\x1a\n')
            with zipfile.ZipFile(ROOT/(p['id']+'.zip')) as z:
                self.assertIn(p['id']+'/shot1.png',z.namelist())
                self.assertNotIn(p['id']+'/topology.svg',z.namelist())
                self.assertIn(p['id']+'/verification.json',z.namelist())
    def test_explained_guides_cover_exact_runnable_commands(self):
        for p in self.projects:
            guides={g['name']:g for g in p['commandGuides']}
            for config in p['configs']:
                guide=guides[config['name']]
                explained=[c['command'] for s in guide['sections'] for c in s['commands']]
                original=[line.strip() for line in config['commands'].splitlines() if line.strip() and not line.strip().startswith('#')]
                self.assertEqual(explained,original)
                self.assertTrue(all(c['explanation'] for s in guide['sections'] for c in s['commands']))
                self.assertNotIn('-vpn-peers]',guide['prompt'])
            text=(SITE/p['assetPath']/'commands-guide.txt').read_text()
            self.assertIn('Switch & Router Commands',text)
            self.assertIn('========================',text)
            self.assertIn('Clock & Time',text)
            with zipfile.ZipFile(ROOT/(p['id']+'.zip')) as z:
                self.assertIn(p['id']+'/commands-guide.txt',z.namelist())
    def test_schema_if_installed(self):
        try:
            import jsonschema
            from gns3server.schemas.topology import TOPOLOGY_SCHEMA
        except ImportError:self.skipTest('Install gns3server and jsonschema for schema validation')
        for p in self.projects:
            f=SITE/p['assetPath']/(p['id']+'.gns3')
            jsonschema.validate(json.loads(f.read_text()),TOPOLOGY_SCHEMA)

if __name__=='__main__':unittest.main(verbosity=2)
