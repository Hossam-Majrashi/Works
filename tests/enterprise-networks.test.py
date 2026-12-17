#!/usr/bin/env python3
"""Structural, source-hash, GNS3 schema, bundle, and offline locale checks for the 9 GNS3 projects."""
import ast
import hashlib
from html.parser import HTMLParser
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE / 'assets/enterprise-networks'
ALL_PROJECTS = json.loads((ROOT / 'manifest.json').read_text())
PT_PROJECTS = [p for p in ALL_PROJECTS if p.get('labType') == 'pt-gns3']


class EnterpriseSources(unittest.TestCase):
    def test_nine_projects_and_page_structure(self):
        self.assertEqual(len(ALL_PROJECTS), 9)
        self.assertEqual(len(PT_PROJECTS), 8)
        self.assertEqual([p['id'] for p in ALL_PROJECTS], [
            'e01-office-dhcp', 'e02-vlan-isolation', 'e03-intervlan-sales-hr',
            'e04-office-dhcp-large', 'e05-two-network-routing', 'e06-business-secure-acl',
            'e07-ospf-two-routers', 'e08-ospf-two-branches', 'e13-campus-ospf',
        ])
        page = (SITE / 'index.html').read_text()
        self.assertNotIn('id="network-projects"', page)
        self.assertNotIn('<script src="network-data.js"></script>', page)
        self.assertEqual(page.count('class="card network-card enterprise-card"'), 9)
        self.assertEqual(page.count('<script src="enterprise-data.js"></script>'), 1)

        class Counts(HTMLParser):
            ranks = []
            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if 'data-network-display-number' in attrs:
                    self.ranks.append(int(attrs['data-network-display-number']))

        counts = Counts()
        counts.feed(page)
        self.assertEqual(counts.ranks, list(range(1, 10)))

    def test_connected_gns3_topologies_and_unique_ports(self):
        for p in PT_PROJECTS:
            topo = json.loads((SITE / p['assetPath'] / (p['id'] + '.gns3')).read_text())['topology']
            nodes = {n['node_id']: n for n in topo['nodes']}
            self.assertEqual(len(nodes), p['count'])
            ports = set()
            graph = {nid: set() for nid in nodes}
            for link in topo['links']:
                self.assertEqual(len(link['nodes']), 2)
                a, b = link['nodes']
                for end in (a, b):
                    key = (end['node_id'], end['adapter_number'], end['port_number'])
                    self.assertNotIn(key, ports)
                    ports.add(key)
                    node = nodes[end['node_id']]
                    self.assertLess(end['adapter_number'], 1 if node['node_type'] == 'vpcs' else node['properties']['adapters'])
                graph[a['node_id']].add(b['node_id'])
                graph[b['node_id']].add(a['node_id'])
            seen = set()
            stack = [next(iter(nodes))]
            while stack:
                n = stack.pop()
                if n not in seen:
                    seen.add(n)
                    stack.extend(graph[n] - seen)
            self.assertEqual(seen, set(nodes), p['id'])

    def test_no_cisco_commands_and_clean_guides(self):
        for p in PT_PROJECTS:
            folder = SITE / p['assetPath']
            for d in p['devices']:
                cfg = (folder / d['file']).read_text()
                self.assertEqual(next(c['commands'] for c in p['configs'] if c['name'] == d['name']), cfg)
                self.assertNotIn('configure terminal', cfg)
                self.assertNotIn('switchport', cfg)
                guide = next(g for g in p['commandGuides'] if g['name'] == d['name'])
                cmds = [i['command'] for s in guide['sections'] for i in s['commands']]
                self.assertEqual(cmds, [l.strip() for l in cfg.splitlines() if l.strip() and not l.strip().startswith('#')])
                self.assertTrue(all(i['explanation'] for s in guide['sections'] for i in s['commands']))

    def test_source_hash_verification_and_actual_captures(self):
        for p in PT_PROJECTS:
            folder = SITE / p['assetPath']
            topology = json.loads((folder / (p['id'] + '.gns3')).read_text())
            configs = {c['name']: c['commands'] for c in p['configs']}
            digest = hashlib.sha256(json.dumps({'topology': topology, 'configs': configs, 'linux': []}, sort_keys=True).encode()).hexdigest()
            self.assertEqual(digest, p['sourceSha256'])
            self.assertEqual(p['verification']['sourceSha256'], digest)
            self.assertTrue(p['verification']['basicChecksPassed'], p['id'])
            self.assertTrue(all(c['passed'] for c in p['verification']['checks']), p['id'])
            self.assertEqual(p['imageName'], 'shot1.png')
            capture = json.loads((folder / 'capture.json').read_text())
            self.assertEqual(capture['sourceSha256'], digest)
            self.assertEqual(capture['kind'], 'actual-application-window')
            self.assertEqual(capture['renderedNodeCount'], p['count'])
            self.assertEqual((folder / 'shot1.png').read_bytes()[:8], b'\x89PNG\r\n\x1a\n')
            self.assertFalse((folder / 'shot1.svg').exists())

    def test_bundles_and_prepare_safety(self):
        for p in PT_PROJECTS:
            with zipfile.ZipFile(SITE / p['downloadPath']) as z:
                self.assertIsNone(z.testzip())
                files = z.namelist()
                for req in ('README.md', 'RUNBOOK.md', 'PACKET-WALK.md', 'SOURCES.md', 'CISCO-MAPPING.md', 'project.json', 'shot1.png', 'verification.json', 'prepare-project.py', 'prepare-image.py'):
                    self.assertIn(p['id'] + '/' + req, files)
                self.assertFalse(any(n.endswith(('.img', '.qcow2', '.iso', '.lab-password', '.pkt')) for n in files))
        spec = importlib.util.spec_from_file_location('prepare_pt', SITE / 'tools/prepare-pt-project.py')
        helper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(helper)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / 'source'
            src.mkdir()
            for dest in (src / 'private', root / 'assets' / 'private'):
                with self.assertRaises(SystemExit):
                    helper.prepare(src, dest, root / 'images')
            existing = root / 'work'
            existing.mkdir()
            (existing / 'keep.txt').write_text('keep')
            with self.assertRaises(SystemExit):
                helper.prepare(src, existing, root / 'images')
            self.assertEqual((existing / 'keep.txt').read_text(), 'keep')

    def test_offline_locales_cover_catalog(self):
        root = SITE / 'assets/network-locales'
        catalog = set(json.loads((root / 'catalog.json').read_text()))
        languages = json.loads((root / 'languages.json').read_text())
        self.assertEqual(len(languages), 48)
        for language in languages:
            data = json.loads((root / (language['code'] + '.json')).read_text())
            self.assertTrue(catalog.issubset(data['strings']), language['code'])
            self.assertTrue(all(isinstance(data['strings'][text], str) and data['strings'][text].strip() for text in catalog))

    def test_installed_gns3_schema(self):
        try:
            import jsonschema
            from gns3server.schemas.topology import TOPOLOGY_SCHEMA
        except ImportError:
            self.skipTest('Install gns3server and jsonschema for schema validation')
        for p in ALL_PROJECTS:
            topology = json.loads((SITE / p['assetPath'] / (p['id'] + '.gns3')).read_text())
            jsonschema.validate(topology, TOPOLOGY_SCHEMA)


if __name__ == '__main__':
    unittest.main(verbosity=2)
