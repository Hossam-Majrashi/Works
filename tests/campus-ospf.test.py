#!/usr/bin/env python3
"""Source consistency and recorded scoped GNS3 checks; NOT a new emulator run."""
import ast
import csv
import hashlib
import importlib.util
import ipaddress
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

SITE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(SITE/'tools'))
from campus_ospf_project import PCS, SUBNETS
ID='e13-campus-ospf';FOLDER=SITE/'assets'/('network-'+ID)
P=json.loads((FOLDER/'project.json').read_text())
T=json.loads((FOLDER/(ID+'.gns3')).read_text())


class CampusOSPF(unittest.TestCase):
    def test_real_gns3_topology_and_source_identity(self):
        self.assertEqual(P['platform'],'gns3');self.assertEqual(P['labType'],'campus-ospf')
        self.assertEqual(P['number'],13);self.assertEqual(P['count'],12)
        ns=T['topology']['nodes'];self.assertEqual(len(ns),12)
        self.assertEqual({n['name'] for n in ns},{'R1','R2','S1','S2'}|{'PC'+str(i) for i in range(1,9)})
        self.assertEqual(sum(n['node_type']=='qemu' for n in ns),4)
        self.assertEqual(sum(n['node_type']=='vpcs' for n in ns),8)
        self.assertFalse(T['auto_start'])
        expected=hashlib.sha256(json.dumps({'topology':T,'configs':{c['name']:c['commands'] for c in P['configs']},'linux':[]},sort_keys=True).encode()).hexdigest()
        self.assertEqual(P['sourceSha256'],expected)
        self.assertEqual(P['verification']['sourceSha256'],expected)
        self.assertFalse(list(FOLDER.glob('*.pkt')))
        self.assertFalse(list((FOLDER/'configs').glob('*.cfg')))
        for n in ns:
            if n['node_type']=='qemu':
                self.assertEqual(n['properties']['hda_disk_image'],'chr-7.20.4.img')
                self.assertEqual(n['properties']['adapters'],26 if n['name'].startswith('S') else 2)
                self.assertTrue(n['properties']['linked_clone'])
                self.assertIn('mac_address',n['properties'])
        self.assertEqual(len({n['properties']['mac_address'] for n in ns if n['node_type']=='qemu'}),4)

    def test_all_links_connected_unique_and_use_actual_ports(self):
        nodes={n['node_id']:n for n in T['topology']['nodes']};byname={n['name']:n for n in nodes.values()}
        links=T['topology']['links'];self.assertEqual(len(links),11)
        ports=set();graph={n:set() for n in nodes};pairs=set()
        for link in links:
            a,b=link['nodes'];self.assertEqual(len(link['nodes']),2)
            pair=[]
            for end in (a,b):
                n=nodes[end['node_id']];port=(n['name'],end['adapter_number']+1)
                self.assertNotIn(port,ports);ports.add(port);pair.append(port)
                self.assertEqual(end['port_number'],0)
                self.assertLess(end['adapter_number'],1 if n['node_type']=='vpcs' else n['properties']['adapters'])
            pairs.add(frozenset(pair));graph[a['node_id']].add(b['node_id']);graph[b['node_id']].add(a['node_id'])
        for pair in [(('R1',2),('R2',2)),(('R1',1),('S1',25)),(('R2',1),('S2',25))]+[((pc,1),(sw,port)) for pc,sw,port,*_ in PCS]:self.assertIn(frozenset(pair),pairs)
        todo=[byname['R1']['node_id']];seen=set()
        while todo:
            n=todo.pop()
            if n not in seen:seen.add(n);todo.extend(graph[n]-seen)
        self.assertEqual(seen,set(nodes))

    def test_static_addressing_vlsm_and_exact_vpcs_startup(self):
        nets={v:ipaddress.ip_network(s) for v,s,*_ in SUBNETS};seen=set()
        for pc,sw,port,vlan,ip,prefix,gw,*_ in PCS:
            self.assertIn(ipaddress.ip_address(ip),nets[vlan]);self.assertIn(ipaddress.ip_address(gw),nets[vlan])
            self.assertNotEqual(ip,gw);self.assertNotIn(ip,seen);seen.add(ip)
            self.assertEqual(ipaddress.ip_interface(ip+'/'+str(prefix)).network,nets[vlan])
            expected=f'set pcname {pc}\nip {ip}/{prefix} {gw}\nsave\n'
            self.assertEqual((FOLDER/'configs'/(pc+'.vpc')).read_text(),expected)
            self.assertEqual(next(n for n in T['topology']['nodes'] if n['name']==pc)['properties']['startup_script'],expected)
        self.assertEqual(nets[30].num_addresses-3,29);self.assertEqual(nets[40].num_addresses-3,61)
        self.assertEqual(len(list(csv.DictReader((FOLDER/'pc-addresses.csv').read_text().splitlines()))),8)

    def test_routeros_ospf_not_cisco_or_static_route_substitute(self):
        for name,vlans in [('R1',(10,20)),('R2',(30,40))]:
            cfg=(FOLDER/'configs'/(name+'.rsc')).read_text()
            self.assertIn('/routing ospf instance add name=ospf-v2 version=2',cfg)
            self.assertIn('/routing ospf area add name=backbone instance=ospf-v2 area-id=0.0.0.0',cfg)
            self.assertIn('interfaces=ether2 networks=192.168.50.0/24 type=broadcast',cfg)
            for v in vlans:
                self.assertIn(f'/interface vlan add name=vlan{v} interface=ether1 vlan-id={v}',cfg)
                self.assertIn('interfaces=vlan'+str(v)+' networks='+str(next(s for vlan,s,*_ in SUBNETS if vlan==v))+' passive\n',cfg)
            self.assertNotIn('passive=yes',cfg) # 7.20.4 uses the passive flag, verified in actual Console.
            for absent in ('/ip route add','chain=forward','/ip firewall nat add','/ip dhcp-server add','enable password','conf t','router ospf 1','1111','2222','3333','4444'):self.assertNotIn(absent,cfg)
            self.assertIn(':global LabPassword',cfg)
            self.assertIn('protocol=ospf action=accept',cfg)
            self.assertIn('/ip service disable',cfg)
        for name,vlans in [('S1',(10,20)),('S2',(30,40))]:
            cfg=(FOLDER/'configs'/(name+'.rsc')).read_text()
            self.assertIn('/ip settings set ip-forward=no',cfg)
            self.assertIn('/interface bridge set br-lab vlan-filtering=yes',cfg)
            for v in vlans:self.assertIn(f'vlan-ids={v} tagged=ether25',cfg)
            for port in [2,3,4]+list(range(6,23))+[26]:self.assertIn(f'/interface ethernet set ether{port} disabled=yes',cfg)
            self.assertNotIn('/ip address add',cfg)

    def test_guides_explain_exact_runnable_config_order(self):
        self.assertEqual(len(P['configs']),12);self.assertEqual(len(P['commandGuides']),12)
        for d in P['devices']:
            cfg=(FOLDER/d['file']).read_text()
            self.assertEqual(next(c['commands'] for c in P['configs'] if c['name']==d['name']),cfg)
            guide=next(g for g in P['commandGuides'] if g['name']==d['name'])
            commands=[i['command'] for s in guide['sections'] for i in s['commands']]
            self.assertEqual(commands,[line.strip() for line in cfg.splitlines() if line.strip() and not line.startswith('#')])
            self.assertTrue(all(i['explanation'] for s in guide['sections'] for i in s['commands']))
        self.assertTrue(all(key in P['documents'] for key in ('implementation','sources','operations','packet')))

    def test_actual_gns3_capture_one_image_and_matching_source(self):
        capture=json.loads((FOLDER/'capture.json').read_text())
        self.assertEqual(capture['kind'],'actual-application-window')
        self.assertEqual(capture['sourceSha256'],P['sourceSha256'])
        self.assertEqual(capture['renderedNodeCount'],12)
        self.assertGreaterEqual(capture['visibleSceneSamples'],10)
        self.assertEqual(capture['deviceState'],'stopped')
        self.assertEqual(capture['configurationState'],'applied-and-basic-verified')
        self.assertTrue(capture['capturedAfterReopenTest'])
        self.assertEqual([f.name for f in FOLDER.glob('shot1.*')],['shot1.png'])
        self.assertEqual((FOLDER/'shot1.png').read_bytes()[:8],b'\x89PNG\r\n\x1a\n')

    def test_recorded_runtime_scope_and_complete_directed_matrices(self):
        proof=P['verification'];self.assertFalse(proof['passed']);self.assertTrue(proof['basicChecksPassed'])
        self.assertTrue(all(c['passed'] for c in proof['checks']))
        tasks={c['task'] for c in proof['checks']}
        for phase in ('Initial','Reopened'):
            for source in range(1,9):
                for target in range(1,9):
                    if source!=target:self.assertIn(f'{phase} PC{source} -> PC{target}',tasks)
        for task in ('Same target working baseline before link failure','OSPF remote route withdrawn during transit failure','Same target fails during transit failure','Local building B routing remains during failure','Same target succeeds after transit restoration'):
            self.assertIn(task,tasks)
        for phase in ('Initial','Restored','Reopened'):
            for router in ('R1','R2'):
                self.assertIn(phase+' '+router+' OSPF Full',tasks)
                self.assertIn(phase+' '+router+' OSPF remote routes',tasks)
        self.assertTrue(proof['notVerified'])
        aggregate=json.loads((SITE/'assets/enterprise-networks/runtime-verification.json').read_text())
        self.assertEqual(aggregate[ID],proof)
        self.assertTrue(all(not r['status'] and not r['actual_result'] for r in csv.DictReader((FOLDER/'results-template.csv').read_text().splitlines())))

    def test_clean_portable_bundle_and_prepare_safety(self):
        with zipfile.ZipFile(SITE/P['downloadPath']) as z:
            self.assertIsNone(z.testzip())
            for file in (ID+'.gns3','README.md','prepare-project.py','prepare-image.py','CISCO-MAPPING.md','verification.json','shot1.png','configs/R1.rsc','configs/S2.rsc','configs/PC8.vpc'):
                self.assertIn(ID+'/'+file,z.namelist())
            self.assertEqual(json.loads(z.read(ID+'/project.json')),P)
            self.assertFalse(any(n.endswith(('.img','.qcow2','.iso','.pkt','.lab-password','.key','.pem','.cfg')) for n in z.namelist()))
        module_spec=importlib.util.spec_from_file_location('prepare',SITE/'tools/prepare-campus-project.py')
        helper=importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(helper)
        ast.parse((FOLDER/'prepare-project.py').read_text())
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);src=root/'source';src.mkdir();dest=root/'existing';dest.mkdir();(dest/'keep').write_text('keep')
            for target in (src/'work',root/'assets'/'work',dest):
                with self.assertRaises(SystemExit):helper.prepare(src,target,root/'images')
            self.assertEqual((dest/'keep').read_text(),'keep')


if __name__=='__main__':unittest.main()
