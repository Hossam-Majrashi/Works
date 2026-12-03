#!/usr/bin/env python3
"""Build twelve business GNS3 scenarios plus the user-topology GNS3 OSPF lab.
No completed client work, run results, proprietary disks or private credentials are fabricated.
"""
from pathlib import Path
import hashlib
import html
import importlib.util
import itertools
import json
import math
import shutil
import uuid
import zipfile
from enterprise_specs import SOURCES, SPECS, VLAN_NAMES, ROLE_VLANS, ROLE_HOSTS, LINUX_IMAGE
from network_documents import blocks as document_blocks
from enterprise_services import service_script
from enterprise_equipment import equipment_counts
from enterprise_specs import DEPARTMENTS
from enterprise_layout import allocate, endpoint_vlans, roles_at, groups_for, site_center, group_position, host_position, zone_svg, extra_switches
from network_command_guide import REFERENCE, REFERENCE_NOTES, build_guide, render_text

SITE=Path(__file__).resolve().parents[1]
ROOT=SITE/'assets/enterprise-networks'
loader=importlib.util.spec_from_file_location('fundamentals',SITE/'tools/build-network-projects.py')
base=importlib.util.module_from_spec(loader);loader.loader.exec_module(base)
CHR_IMAGE=base.IMAGE

def uid(value):return str(uuid.uuid5(uuid.NAMESPACE_URL,'hossam-enterprise-networks/business-v3/'+value))
def esc(value):return html.escape(str(value),quote=True)
def text(path,content):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(content,encoding='utf-8')
def data(path,value):text(path,json.dumps(value,ensure_ascii=False,indent=2)+'\n')
def body(lines):return '\n'.join(lines)+'\n'

def legacy_allocate(spec):
    """Find an exact count with <=16 connected hosts per access switch, including servers."""
    n=spec['sites'];roles=[r for r in spec['roles'] if r!='EXT-PROBE']
    fixed=1+3*n+len(spec['roles']) # ISP + (edge, firewall, core) per site + Linux
    minimum=[len(spec['vlans'])]+[len([v for v in spec['vlans'] if v!=20])]*(n-1)
    best=None
    for pc in range(max(sum(minimum),spec['count']-fixed-25),spec['count']-fixed):
        def compositions(total,parts,prefix=()):
            if parts==1:
                yield prefix+(total,);return
            for first in range(1,total-parts+2):yield from compositions(total-first,parts-1,prefix+(first,))
        for counts in compositions(pc,n):
            if any(a<b for a,b in zip(counts,minimum)):continue
            switches=[max(math.ceil((c+(len(roles) if i==0 else 0))/16),3 if spec['slug']=='multi-floor' and i==0 else 1) for i,c in enumerate(counts)]
            if fixed+pc+sum(switches)!=spec['count']:continue
            weights=[2]+[1]*(n-1) if n>1 else [1]
            score=sum(abs(c-pc*w/sum(weights)) for c,w in zip(counts,weights))
            candidate=(score,counts,switches)
            if best is None or candidate<best:best=candidate
    if best is None:raise ValueError('Cannot allocate '+spec['slug'])
    return best[1],best[2]

def research_markdown(keys):
    return '\n\n'.join(f'### {SOURCES[k][0]}\n- النوع: {SOURCES[k][2]}\n- الرابط: {SOURCES[k][1]}\n- ما أُخذ منه: {SOURCES[k][3]}' for k in keys)

def build(number,spec):
    ident=f'e{number:02d}-{spec["slug"]}';short=ident.split('-')[0]
    folder=SITE/'assets'/('network-'+ident);folder.mkdir(parents=True,exist_ok=True)
    pc_counts,switch_counts=allocate(spec)
    nodes=[];links=[];configs={};devices=[];addresses=[];linux=[];sites=[];policies=[];drawings=[];departments=[]
    total_width=sum(max(1100,n*340) for n in switch_counts)+200*(spec['sites']-1)
    cursor=-total_width/2
    def node(name,kind,x,y,adapters=1,role=None):
        properties={'startup_script':''} if kind=='pc' else {'qemu_path':'qemu-system-x86_64','hda_disk_image':LINUX_IMAGE if kind=='linux' else CHR_IMAGE,'hda_disk_interface':'virtio','ram':(1536 if role=='NMS' else 512 if role in ('CAMERA','SIP-PHONE') else 1024) if kind=='linux' else 256,'cpus':1,'adapters':adapters,'adapter_type':'virtio-net-pci','platform':'x86_64','linked_clone':True,'boot_priority':'c','options':'','process_priority':'normal','on_close':'shutdown_signal' if kind=='linux' else 'power_off','usage':'Read README. Private working disks only; no runtime acceptance claim.'}
        if kind=='linux':
            properties['cdrom_image']='seed-'+uid(ident+'/'+name)+'.iso'
            raw=uuid.UUID(uid(ident+'/'+name)).hex
            properties['mac_address']='02:'+':'.join(raw[i:i+2] for i in range(0,10,2))
        result={'node_id':uid(ident+'/'+name),'name':name,'node_type':'vpcs' if kind=='pc' else 'qemu','compute_id':'local','console_type':'telnet','console_auto_start':False,'x':int(x),'y':int(y),'z':1,
                'symbol':(':/symbols/affinity/circle/blue/camera.svg' if role=='CAMERA' else ':/symbols/affinity/circle/blue/storage.svg' if role=='NVR' else ':/symbols/affinity/circle/blue/printer.svg' if role in ('PRINTER','LABEL-PRINTER') else ':/symbols/affinity/circle/blue/ip_phone.svg' if role=='SIP-PHONE' else ':/symbols/vpcs_guest.svg' if kind=='pc' else ':/symbols/ethernet_switch.svg' if kind=='switch' else ':/symbols/server.svg' if kind=='linux' else ':/symbols/router.svg'),
                'label':{'text':name,'x':-30,'y':-27,'rotation':0,'style':('font-family: TypeWriter;font-size: 12.0;font-weight: bold;fill: #036987;fill-opacity: 1.0;' if role in ('CAMERA','NVR','PRINTER','LABEL-PRINTER','SIP-PHONE') else 'font-family: TypeWriter;font-size: 10.0;font-weight: bold;fill: #18223c;fill-opacity: 1.0;')},'properties':properties}
        nodes.append(result)
        ext='vpc' if kind=='pc' else ('sh' if kind=='linux' else 'rsc')
        devices.append({'name':name,'kind':kind,'file':('services/' if kind=='linux' else 'configs/')+name+'.'+ext,'role':role})
        return result
    def connect(a,ap,b,bp):
        links.append({'link_id':uid(ident+'/'+a['name']+'/'+str(ap)+'/'+b['name']+'/'+str(bp)),
                      'nodes':[{'node_id':a['node_id'],'adapter_number':ap,'port_number':0},{'node_id':b['node_id'],'adapter_number':bp,'port_number':0}]})
    def address(name,interface,ip,vlan=None):addresses.append({'device':name,'interface':interface,'address':ip,'vlan':vlan})
    provider=node('LAB-ISP','router',0,-1400,spec['sites']+(1 if 'EXT-PROBE' in spec['roles'] else 0))
    provider_lines=base.base_config('LAB-ISP')+['/interface bridge add name=loop protocol-mode=none','/ip address add address=198.18.255.1/32 interface=loop','/ip dns set allow-remote-requests=yes','/ip dns static add name=wan.test address=198.18.255.1']
    address('LAB-ISP','loop','198.18.255.1/32')
    if 'EXT-PROBE' in spec['roles']:
        ext=node('EXT-PROBE','linux',-450,-1400,role='EXT-PROBE')
        connect(provider,spec['sites'],ext,0)
        provider_lines+= [f'/ip address add address=198.18.0.1/24 interface=ether{spec["sites"]+1}',f'/ip dns static add name=portal.{short}.test address=203.0.113.6']
        linux.append({'name':'EXT-PROBE','role':'EXT-PROBE','ip':'198.18.0.10','gateway':'198.18.0.1','dns':'198.18.0.1','vlan':0,'mac':ext['properties']['mac_address'],'seed':ext['properties']['cdrom_image'],'file':'services/EXT-PROBE.sh'})
        address('EXT-PROBE','eth0','198.18.0.10/24')
    for si,(pc_count,sw_count) in enumerate(zip(pc_counts,switch_counts),1):
        prefix='HQ' if si==1 else f'BR{si-1}';width=max(1100,sw_count*340);center,site_y=site_center(spec,si)
        site_endpoint_vlans=endpoint_vlans(spec,si)
        role_list=roles_at(spec,si)
        vlans=sorted(set(site_endpoint_vlans+[ROLE_VLANS[r] for r in role_list]+[99]))
        isp=f'192.0.2.{si*4+1}';edgewan=f'192.0.2.{si*4+2}';edgelan=f'203.0.113.{si*4+1}';fwwan=f'203.0.113.{si*4+2}'
        detached=80 if 'DMZ' in role_list else 70 if 'OT-SIM' in role_list else 30 if 'hospitality' in spec['features'] and si==1 else None
        extra=extra_switches(spec,si);core_ports=sw_count+extra+1
        edge=node(prefix+'-EDGE','router',center,site_y-1000,2)
        fw=node(prefix+'-FW','router',center,site_y-750,3 if detached else 2)
        core=node(prefix+'-CORE','switch',center,site_y-450,core_ports)
        connect(provider,si-1,edge,0);connect(edge,1,fw,0);connect(fw,1,core,0)
        provider_lines += [f'/ip address add address={isp}/30 interface=ether{si}',f'/ip route add dst-address=203.0.113.{si*4}/30 gateway={edgewan}']
        address('LAB-ISP',f'ether{si}',isp+'/30');address(edge['name'],'ether1',edgewan+'/30');address(edge['name'],'ether2',edgelan+'/30');address(fw['name'],'ether1',fwwan+'/30')
        edge_lines=base.base_config(edge['name'])+[f'/ip address add address={edgewan}/30 interface=ether1',f'/ip address add address={edgelan}/30 interface=ether2',f'/ip route add dst-address=0.0.0.0/0 gateway={isp}',f'/ip route add dst-address=10.{si}.0.0/16 gateway={fwwan}',f'/ip route add dst-address={"10.1.99.20" if "NMS" in spec["roles"] else "10.1.40.10"}/32 gateway={fwwan}',f'/ip service set ssh disabled=no address=10.{si}.99.0/24',
            '/ip firewall filter add chain=input connection-state=established,related action=accept','/ip firewall filter add chain=input connection-state=invalid action=drop',f'/ip firewall filter add chain=input src-address=10.{si}.99.0/24 protocol=tcp dst-port=22 action=accept','/ip firewall filter add chain=input protocol=icmp action=accept','/ip firewall filter add chain=input action=drop','/ip firewall filter add chain=forward connection-state=invalid action=drop',f'/ip firewall filter add chain=forward src-address=10.{si}.0.0/16 action=drop comment="No private cleartext site traffic through ISP"']
        configs[edge['name']]=body(edge_lines)
        fw_lines=base.base_config(fw['name'])+['/interface list add name=LAN','/interface list add name=WAN','/interface list member add list=WAN interface=ether1',f'/ip address add address={fwwan}/30 interface=ether1',f'/ip route add dst-address=0.0.0.0/0 gateway={edgelan}',f'/ip service set ssh disabled=no address=10.{si}.99.0/24,10.1.99.0/24','/ip dns set allow-remote-requests=yes servers=10.1.40.10']
        for vlan in vlans:
            fw_lines += [f'/interface vlan add name=vlan{vlan} vlan-id={vlan} interface=ether{3 if vlan==detached else 2}',f'/interface list member add list=LAN interface=vlan{vlan}',f'/ip address add address=10.{si}.{vlan}.1/24 interface=vlan{vlan}']
            address(fw['name'],f'vlan{vlan}',f'10.{si}.{vlan}.1/24',vlan)
            if vlan in site_endpoint_vlans:
                fw_lines += [f'/ip pool add name=pool{vlan} ranges=10.{si}.{vlan}.100-10.{si}.{vlan}.249',f'/ip dhcp-server add name=dhcp{vlan} interface=vlan{vlan} address-pool=pool{vlan} lease-time=8h disabled=no',f'/ip dhcp-server network add address=10.{si}.{vlan}.0/24 gateway=10.{si}.{vlan}.1 dns-server=10.{si}.{vlan}.1']
        if detached:
            fw_lines += ['/interface vlan add name=vlan98 vlan-id=98 interface=ether3','/interface list member add list=LAN interface=vlan98',f'/ip address add address=10.{si}.98.1/24 interface=vlan98']
            address(fw['name'],'vlan98',f'10.{si}.98.1/24',98)
        fw_lines+=['/ip firewall filter add chain=input connection-state=established,related action=accept','/ip firewall filter add chain=input connection-state=invalid action=drop','/ip firewall filter add chain=input in-interface-list=LAN protocol=udp dst-port=67 action=accept','/ip firewall filter add chain=input in-interface-list=LAN protocol=udp dst-port=53 action=accept','/ip firewall filter add chain=input in-interface-list=LAN protocol=tcp dst-port=53 action=accept','/ip firewall filter add chain=input in-interface-list=LAN protocol=icmp action=accept',f'/ip firewall filter add chain=input in-interface=vlan99 src-address=10.{si}.99.0/24 protocol=tcp dst-port=22 action=accept']
        if spec['sites']>1:
            fw_lines+=['/interface wireguard add name=wg-sites listen-port=51820 mtu=1420',f'/ip address add address=10.254.0.{si}/24 interface=wg-sites']
            peers=range(2,spec['sites']+1) if si==1 else [1]
            for remote in peers:
                fw_lines += [f'/ip firewall filter add chain=input in-interface=ether1 src-address=203.0.113.{remote*4+2} protocol=udp dst-port=51820 action=accept']
            fw_lines += ['/ip firewall filter add chain=input in-interface=wg-sites src-address=10.1.99.0/24 protocol=tcp dst-port=22 action=accept','/ip firewall filter add chain=input in-interface=wg-sites src-address=10.254.0.0/24 protocol=icmp action=accept']
            for remote in peers:
                key=f'PeerKey{remote}'
                # Each branch is a separate /16. No overlapping peer allowed-address ranges.
                peer_lines=[f'# SECOND STAGE on {fw["name"]}: public key from site {remote}, never private key.',f'# :global {key} "OTHER_SITE_PUBLIC_KEY"',f':global {key}',f':if ([:len ${key}] != 44) do={{ :error "Set {key} to the OTHER site public key first" }}',f'/interface wireguard peers add interface=wg-sites public-key=${key} allowed-address=10.254.0.{remote}/32,10.{remote}.0.0/16 endpoint-address=203.0.113.{remote*4+2} endpoint-port=51820 persistent-keepalive=25s',f'/ip route add dst-address=10.{remote}.0.0/16 gateway=wg-sites',f'/ip route add blackhole dst-address=10.{remote}.0.0/16 distance=254']
                configs[fw['name']+f'-peer-{remote}']=body(peer_lines)
                # A discard route prevents RFC1918 leak while wg-sites is disabled.
        fw_lines += ['/ip firewall filter add chain=input action=drop comment="INPUT default deny"','/ip firewall filter add chain=forward connection-state=established,related action=accept','/ip firewall filter add chain=forward connection-state=invalid action=drop']
        # Ordered exceptions become the visible policy matrix as well as executable rules.
        def allow(src,dst,proto=None,ports=None,comment='',interface=None):
            line=f'/ip firewall filter add chain=forward src-address={src} dst-address={dst}'
            if interface:line+=' in-interface='+interface
            if proto:line+=' protocol='+proto
            if ports:line+=' dst-port='+ports
            fw_lines.append(line+' action=accept comment="'+comment+'"')
            policies.append({'site':prefix,'chain':'forward','source':src,'destination':dst,'protocol':proto or 'IP','ports':ports or '—','ingress':interface or 'any','egress':'any','decision':'ALLOW','reason':comment})
        # Guest deny is BEFORE broad operations access. Router-local DHCP/DNS remain usable.
        if 30 in vlans:
            for private in ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16'):
                fw_lines.append(f'/ip firewall filter add chain=forward src-address=10.{si}.30.0/24 dst-address={private} action=drop comment="GUEST internal deny"')
                policies.append({'site':prefix,'chain':'forward','source':f'10.{si}.30.0/24','destination':private,'protocol':'IP','ports':'—','ingress':'any','egress':'any','decision':'DENY','reason':'Guest cannot initiate internal connections'})
        allow(f'10.{si}.99.0/24','10.0.0.0/8',comment='Local operations to internal lab zones',interface='vlan99')
        if si!=1:allow('10.1.99.0/24',f'10.{si}.0.0/16',comment='HQ operations over WireGuard',interface='wg-sites')
        allow('10.0.0.0/8','10.1.40.10','udp','53,123','Corporate DNS and lab NTP')
        allow('10.0.0.0/8','10.1.40.10','tcp','53','Corporate DNS TCP')
        # DNS service traffic from the branch router itself is output, not forward.
        source_sites=range(1,spec['sites']+1) if si==1 else [si]
        for source_site in source_sites:
            source_vlans=endpoint_vlans(spec,source_site)
            for v in source_vlans:
                if v in (30,55,60,70,99):continue
                if 'APP' in spec['roles']:allow(f'10.{source_site}.{v}.0/24','10.1.40.20','tcp','443','Application connectivity fixture only')
                if 'files' in spec['features'] and v in (10,20,21,22,23,24):allow(f'10.{source_site}.{v}.0/24','10.1.40.10','tcp','445','Authenticated company file share')
            if 'voice' in spec['features'] and 60 in source_vlans:
                allow(f'10.{source_site}.60.0/24','10.1.60.10','udp','5060,10000-10100','SIP and RTP to PBX only')
                allow('10.1.60.10',f'10.{source_site}.60.0/24','udp','5060,10000-10100','PBX media return and signalling')
        for printer_site in range(1,spec['sites']+1):
            if si!=1 and printer_site!=si:continue
            for source_site in source_sites:
                for v in (10,20,21,22,23,24,50):
                    if v in endpoint_vlans(spec,source_site):allow(f'10.{source_site}.{v}.0/24',f'10.{printer_site}.56.0/24','tcp','631','Authorized department to local IPP print service')
        for camera_site in range(1,spec['sites']+1):
            if si==1 or si==camera_site:allow('10.1.57.20',f'10.{camera_site}.57.0/24','tcp','8080','HQ NVR pulls synthetic camera snapshots only')
        if 'ot' in spec['features']:allow('10.1.40.30','10.1.70.10','tcp','502','Historian reads synthetic OT registers')
        log_ip='10.1.99.20' if 'NMS' in spec['roles'] else '10.1.40.10'
        for source_site in source_sites:
            allow(f'10.{source_site}.99.0/24',log_ip,'udp','514','Network equipment syslog')
        if detached:allow(f'10.{si}.98.0/24',log_ip,'udp','514','Dedicated security-zone switch management logs')
        if si>1:
            fw_lines += [f'/ip firewall nat add chain=srcnat src-address={edgelan} dst-address={log_ip} out-interface=wg-sites action=src-nat to-addresses=10.{si}.99.1 comment="Edge log source inside peer allowed range"']
        allow(edgelan,log_ip,'udp','514','Local edge syslog from documented transit address')
        if 'dmz' in spec['features'] and si==1:
            fw_lines += ['/ip firewall nat add chain=dstnat in-interface=ether1 protocol=tcp dst-port=443 action=dst-nat to-addresses=10.1.80.10 to-ports=443 comment="Only public HTTPS fixture"']
            allow('0.0.0.0/0','10.1.80.10','tcp','443','Published HTTPS only',interface='ether1')
        # Blocks cleartext cross-site fall-through and DMZ/OT/POS general Internet egress.
        fw_lines += ['/ip firewall filter add chain=forward dst-address=10.0.0.0/8 action=drop comment="Internal default deny; no cleartext fallback"']
        for v in (50,55,57,60,70,80):
            if v in vlans:fw_lines.append(f'/ip firewall filter add chain=forward in-interface=vlan{v} out-interface-list=WAN action=drop comment="Restricted zone has no general WAN access"')
        fw_lines += ['/ip firewall filter add chain=forward in-interface-list=LAN out-interface-list=WAN action=accept comment="Permitted zones to simulated WAN"','/ip firewall filter add chain=forward action=drop comment="FORWARD default deny"',f'/ip firewall nat add chain=srcnat src-address=10.{si}.99.0/24 dst-address={edgelan} action=accept comment="Routed management to own edge"','/ip firewall nat add chain=srcnat out-interface-list=WAN action=masquerade']
        policies += [
            {'site':prefix,'chain':'forward','source':'0.0.0.0/0','destination':'10.0.0.0/8','protocol':'IP','ports':'—','ingress':'any','egress':'any','decision':'DENY','reason':'Internal default deny after explicit exceptions'},
            *[{'site':prefix,'chain':'forward','source':'0.0.0.0/0','destination':'0.0.0.0/0','protocol':'IP','ports':'—','ingress':f'vlan{v}','egress':'WAN','decision':'DENY','reason':'Restricted zone has no general WAN access'} for v in (50,55,57,60,70,80) if v in vlans],
            {'site':prefix,'chain':'forward','source':'0.0.0.0/0','destination':'0.0.0.0/0','protocol':'IP','ports':'—','ingress':'LAN','egress':'WAN','decision':'ALLOW','reason':'Permitted zones to simulated WAN after restricted-zone drops'},
            {'site':prefix,'chain':'forward','source':'0.0.0.0/0','destination':'0.0.0.0/0','protocol':'IP','ports':'—','ingress':'any','egress':'any','decision':'DENY','reason':'Final forward default deny'}]
        configs[fw['name']]=body(fw_lines)
        # Core is deliberately L2; inter-VLAN inspection stays on the firewall.
        core_lines=base.base_config(core['name'])+['/interface bridge add name=br-core protocol-mode=rstp vlan-filtering=no']
        for port in range(1,core_ports+1):core_lines += [f'/interface bridge port add bridge=br-core interface=ether{port} ingress-filtering=yes frame-types=admit-only-vlan-tagged']
        for v in vlans:
            tagged=','.join((['br-core'] if v==99 else [])+[f'ether{p}' for p in range(1,core_ports+1)])
            core_lines += [f'/interface bridge vlan add bridge=br-core vlan-ids={v} tagged={tagged}']
        core_lines+= [f'/interface vlan add name=mgmt interface=br-core vlan-id=99',f'/ip address add address=10.{si}.99.2/24 interface=mgmt',f'/ip route add dst-address=0.0.0.0/0 gateway=10.{si}.99.1','/interface bridge set br-core vlan-filtering=yes']+switch_security(si)
        configs[core['name']]=body(core_lines);address(core['name'],'mgmt',f'10.{si}.99.2/24',99)
        groups=groups_for(spec,si,pc_count)
        distribution=[];distribution_ports={}
        for di in range(extra):
            dist=node(prefix+f'-DIST{di+1}','switch',center+(di*2-1)*950,site_y+100,sw_count+1)
            connect(core,sw_count+di+1,dist,0);distribution.append(dist);distribution_ports[di]=1
            dist_lines=base.base_config(dist['name'])+['/interface bridge add name=br-dist protocol-mode=rstp vlan-filtering=no']
            for port in range(1,sw_count+2):dist_lines += [f'/interface bridge port add bridge=br-dist interface=ether{port} ingress-filtering=yes frame-types=admit-only-vlan-tagged']
            for v in vlans:
                tagged=','.join((['br-dist'] if v==99 else [])+[f'ether{port}' for port in range(1,sw_count+2)])
                dist_lines += [f'/interface bridge vlan add bridge=br-dist vlan-ids={v} tagged={tagged}']
            dist_lines += ['/interface vlan add name=mgmt interface=br-dist vlan-id=99',f'/ip address add address=10.{si}.99.{3+di}/24 interface=mgmt',f'/ip route add dst-address=0.0.0.0/0 gateway=10.{si}.99.1','/interface bridge set br-dist vlan-filtering=yes']+switch_security(si)
            configs[dist['name']]=body(dist_lines);address(dist['name'],'mgmt',f'10.{si}.99.{3+di}/24',99)
        assert len(groups)==sw_count
        for index,group in enumerate(groups,1):
            x,y=group_position(spec,si,index-1,group);zone=group[0]['placementVlan']
            sw=node(prefix+f'-ACC{index:02d}-'+VLAN_NAMES[zone],'switch',x,y,len(group)+1)
            if zone==detached:connect(fw,2,sw,0)
            elif distribution and ((spec['layout']=='floors' and (index-1)//4>0) or (spec['layout']=='warehouse' and zone in (50,55,56))):
                di=min((index-1)//4-1,len(distribution)-1) if spec['layout']=='floors' else 0
                connect(distribution[di],distribution_ports[di],sw,0);distribution_ports[di]+=1
            else:connect(core,index,sw,0)
            equipment=equipment_counts(group);physical_vlans=sorted({h['vlan'] for h in group})
            detail='VLANs '+', '.join(map(str,physical_vlans))+f' | Phones {equipment["phones"]} | Printers {equipment["printers"]} | Cameras {equipment["cameras"]}'
            drawings.append({'drawing_id':uid(ident+'/zone/'+prefix+'/'+str(index)),'x':int(x-400),'y':int(y-110),'z':-10,'rotation':0,'locked':True,'svg':zone_svg(prefix+' | '+DEPARTMENTS[zone][1],detail)})
            departments.append({'site':prefix,'vlan':zone,'ar':DEPARTMENTS[zone][0],'en':DEPARTMENTS[zone][1],'access':sw['name'],'devices':[h['name'] for h in group],'vlans':physical_vlans,'deviceVlans':{h['name']:h['vlan'] for h in group}})
            sw_lines=base.base_config(sw['name'])+['/interface bridge add name=br-access protocol-mode=rstp vlan-filtering=no','/interface bridge port add bridge=br-access interface=ether1 ingress-filtering=yes frame-types=admit-only-vlan-tagged']
            members={}
            for k,h in enumerate(group):
                v=h['vlan'];port=k+2;members.setdefault(v,[]).append(f'ether{port}')
                hx,hy=host_position(x,y,k)
                host=node(h['name'],h['kind'],hx,hy,role=h.get('role'))
                connect(sw,port-1,host,0)
                sw_lines += [f'/interface bridge port add bridge=br-access interface=ether{port} pvid={v} ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes']
                if h['kind']=='pc':
                    configs[h['name']]=body([f'set pcname {h["name"]}','ip dhcp','save'])
                    address(h['name'],'eth0',f'DHCP: 10.{si}.{v}.100–249; read actual lease',v)
                else:
                    ip=f'10.{si}.{v}.{h.get("host",ROLE_HOSTS[h["role"]])}'
                    linux.append({'name':h['name'],'role':h['role'],'ip':ip,'gateway':f'10.{si}.{v}.1','dns':'10.1.40.10','vlan':v,'mac':host['properties']['mac_address'],'seed':host['properties']['cdrom_image'],'file':'services/'+h['name']+'.sh',**{key:h[key] for key in ('extension','cameraLabel','placementVlan') if key in h}})
                    address(h['name'],'eth0',ip+'/24',v)
            management_vlan=98 if zone==detached else 99
            for v in sorted(set(members)|{management_vlan}):
                tagged='br-access,ether1' if v==management_vlan else 'ether1';untagged=(','.join(members[v])) if v in members else ''
                sw_lines += [f'/interface bridge vlan add bridge=br-access vlan-ids={v} tagged={tagged}'+(' untagged='+untagged if untagged else '')]
            sw_lines += [f'/interface vlan add name=mgmt interface=br-access vlan-id={management_vlan}',f'/ip address add address=10.{si}.{management_vlan}.{64+index}/24 interface=mgmt',f'/ip route add dst-address=0.0.0.0/0 gateway=10.{si}.{management_vlan}.1','/interface bridge set br-access vlan-filtering=yes']+switch_security(si)
            configs[sw['name']]=body(sw_lines);address(sw['name'],'mgmt',f'10.{si}.{management_vlan}.{64+index}/24',management_vlan)
        site_equipment=equipment_counts([h for group in groups for h in group])
        drawings.append({'drawing_id':uid(ident+'/equipment/'+prefix),'x':int(center-400),'y':int(site_y-200),'z':-10,'rotation':0,'locked':True,'svg':zone_svg(prefix+' | OFFICE EQUIPMENT',f'PHONES {site_equipment["phones"]}   PRINTERS {site_equipment["printers"]}   CAMERAS {site_equipment["cameras"]}   NVR {site_equipment["nvr"]}',height=95)})
        sites.append({'name':prefix,'number':si,'pcCount':pc_count,'switchCount':sw_count,'vlans':vlans,'publicIP':fwwan,'layout':spec['layout']})
        cursor+=width+200
    configs['LAB-ISP']=body(provider_lines)
    log_ip='10.1.99.20' if 'NMS' in spec['roles'] else '10.1.40.10'
    for dev in devices:
        if dev['kind'] not in ('linux','pc') and dev['name']!='LAB-ISP':
            src=(' src-address=10.'+str(next(s['number'] for s in sites if dev['name']==s['name']+'-FW'))+'.99.1') if dev['name'].endswith('-FW') else ''
            configs[dev['name']]+=body([f'/system logging action add name=cvremote target=remote remote={log_ip} remote-port=514'+src,'/system logging add topics=warning action=cvremote','/system logging add topics=error action=cvremote','/system logging add topics=info action=cvremote'])
    if 'hospitality' in spec['features']:
        configs['HQ-FW-hotspot-OPTIONAL']=body(['# Optional stage after base acceptance. Not applied by default. RouterOS device-mode/licensing may block HotSpot.',':global LabPassword',':if ([:len $LabPassword] < 16) do={ :error "Set LabPassword first" }','/ip hotspot profile add name=guest-profile hotspot-address=10.1.30.1 dns-name=login.guest.test login-by=http-chap','/ip hotspot add name=guest-portal interface=vlan30 address-pool=pool30 profile=guest-profile disabled=no','/ip hotspot user add name=guest-lab password=$LabPassword server=guest-portal','# Isolated demonstration only. No production TLS certificate, vouchers or wireless client isolation are claimed.'])
    project={**spec,'id':ident,'number':number,'linux':linux,'sitePlan':sites,'departments':departments}
    for d in linux:configs[d['name']]=service_script(d,project,linux)
    names={n['node_id']:n for n in nodes};wiring=[]
    for link in links:
        ends=[]
        for end in link['nodes']:
            n=names[end['node_id']];p=end['adapter_number'];kind=next(d['kind'] for d in devices if d['name']==n['name'])
            ends.append(n['name']+':'+('eth0' if kind in ('pc','linux') else 'ether'+str(p+1)))
        wiring.append(' ↔ '.join(ends))
    assert len(nodes)==spec['count'],(ident,len(nodes))
    checks=acceptance(project)
    topo={'project_id':uid(ident),'name':ident+'-business-v3','type':'topology','revision':9,'version':'2.2.61','auto_start':False,'auto_close':True,'auto_open':False,'scene_width':max(2400,2*max(abs(n['x']) for n in nodes)+1200),'scene_height':max(2000,2*max(abs(n['y']) for n in nodes)+1200),'zoom':45,'show_interface_labels':True,'topology':{'nodes':nodes,'links':links,'drawings':drawings,'computes':[]}}
    data(folder/(ident+'.gns3'),topo)
    kinds={d['name']:d['kind'] for d in devices};guides=[]
    # Network appliances precede helper peer stages and endpoint configs in the UI.
    ordered=sorted(configs,key=lambda k:({'router':0,'switch':1,'linux':2,'pc':3}.get(kinds.get(k,'router'),0),k))
    for name in ordered:
        kind=kinds.get(name,'router');file=next((d['file'] for d in devices if d['name']==name),'configs/'+name+'.rsc')
        text(folder/file,configs[name])
        if kind=='linux':
            role=next(d['role'] for d in linux if d['name']==name)
            guides.append({'name':name,'target':name,'kind':kind,'prompt':f'labadmin@{name.lower()}:~$','sections':[
                {'title':'Linux Network — فحص الشبكة','description':'تنفذ داخل آلة Linux الخاصة بهذا الدور، وليس على جهازك المضيف.','commands':[{'command':'ip -br address; ip route','explanation':'فحص العنوان والبوابة اللذين تجهزهما cloud-init.'},{'command':'sudo cloud-init status --long','explanation':'التأكد من انتهاء تهيئة الدور وعدم الخلط بينها وبين نجاح اختبارات القبول.'}]},
                {'title':'Service & Security — الخدمة والحماية','description':f'الدور {role}؛ الإعداد الكامل في {file}. الحزم مثبتة مسبقًا في صورة الأساس.','commands':[{'command':'sudo ss -lntup','explanation':'مقارنة المنافذ المستمعة بمصفوفة الوصول.'},{'command':'sudo nft list ruleset','explanation':'فحص حماية الخادم؛ المرور داخل VLAN واحدة لا يمر بالجدار الناري الحدودي.'},{'command':'sudo journalctl -b --no-pager -p warning','explanation':'قراءة التحذيرات قبل محاولة تغيير إعدادات الشبكة.'}]}]})
        else:
            guide=build_guide(name,configs[name],kind)
            guide['target']=name.split('-peer-')[0].removesuffix('-hotspot-OPTIONAL');guide['prompt']=f'{name}>' if kind=='pc' else f'[admin@{guide["target"]}] >'
            guides.append(guide)
    text(folder/'commands.txt','\n\n'.join(f'===== {name} =====\n{configs[name]}' for name in ordered))
    text(folder/'commands-guide.txt',render_text(spec['title'],guides))
    text(folder/'SOURCES.md','# مراجع وقرارات التصميم\n\nهذه نماذج أعمال مركبة من مبادئ ومناقشات علنية، وليست نسخًا معتمدة لشبكات الشركات المذكورة في المنتديات.\n\n'+research_markdown(spec['sources']))
    data(folder/'project-spec.json',project);data(folder/'acceptance-tests.json',checks);data(folder/'access-matrix.json',policies)
    text(folder/'addresses.csv','device,interface,address,vlan\n'+'\n'.join(','.join(str(a.get(k) or '') for k in ('device','interface','address','vlan')) for a in addresses)+'\n')
    text(folder/'wiring.txt',body(wiring))
    matrix_keys=('site','chain','source','destination','protocol','ports','ingress','egress','decision','reason')
    text(folder/'access-matrix.csv',','.join(matrix_keys)+'\n'+'\n'.join(','.join('"'+str(p[k]).replace('"','""')+'"' for k in matrix_keys) for p in policies)+'\n')
    text(folder/'results-template.csv','test_id,expected,actual,passed,operator,observed_at,evidence_path,notes\n'+''.join(f'{i},"{c["expected"].replace(chr(34),chr(34)*2)}",,,,,,\n' for i,c in enumerate(checks,1)))
    for source,target in [('prepare-enterprise-project.py','prepare-project.py'),('prepare-network-image.py','prepare-chr.py')]:shutil.copyfile(SITE/'tools'/source,folder/target)
    digest=hashlib.sha256(json.dumps({'topology':topo,'configs':configs,'linux':linux},sort_keys=True).encode()).hexdigest()
    proof={'passed':False,'scope':'runtime-unverified','sourceSha256':digest,'reason':'Generated source/configuration and structural checks are not GNS3 functional or security acceptance. Old fundamentals results do not apply.'}
    record_path=ROOT/'runtime-verification.json'
    records=json.loads(record_path.read_text()) if record_path.exists() else {}
    candidate=records.get(ident)
    if candidate and candidate.get('sourceSha256')==digest:
        proof=candidate
        proof['passed']=False # Full project acceptance has NOT been established.
    data(folder/'verification.json',proof)
    capture_path=folder/'capture.json'
    capture=json.loads(capture_path.read_text()) if capture_path.exists() else {}
    real_capture=((folder/'shot1.png').exists() and capture.get('sourceSha256')==digest
                  and capture.get('kind')=='actual-application-window' and capture.get('deviceState')=='stopped'
                  and capture.get('renderedNodeCount')==len(nodes) and capture.get('visibleSceneSamples',0)>=10)
    image_name='shot1.png' if real_capture else 'shot1.svg'
    ram=sum(n['properties'].get('ram',0) for n in nodes)/1024
    entry={'id':ident,'number':number,'title':spec['title'],'en':spec['en'],'description':spec['need'],'delta':spec['delta'],'count':len(nodes),'chrCount':sum(d['kind'] in ('router','switch') for d in devices),'linuxCount':len(linux),'ramGiB':round(ram,1),'recommendedRamGiB':math.ceil(ram*1.3+3),'skills':['Firewall','Core / Access','802.1Q']+(['WireGuard'] if spec['sites']>1 else [])+([ 'IT / OT' ] if 'ot' in spec['features'] else []),'devices':devices,'configs':[{'name':name,'commands':configs[name]} for name in ordered],'commandGuides':guides,'commandReference':REFERENCE,'commandNotes':REFERENCE_NOTES+['Linux: الإعداد الأولي عبر cloud-init في نسخة عمل خاصة؛ أسرار seed ISO لا تُنشر.','الجدار الناري هنا RouterOS stateful L3/L4، وليس ادعاء NGFW/IPS أو فلترة تطبيقات.'],'tests':checks,'addresses':addresses,'wiring':wiring,'status':'partial-runtime-checks-passed' if proof.get('basicChecksPassed') else 'source-ready-runtime-unverified','imageName':image_name,'imageWidth':capture.get('width',1360) if real_capture else 1360,'imageHeight':capture.get('height',900) if real_capture else 900,'verification':proof,'sourceSha256':digest,'assetPath':'assets/network-'+ident,'downloadPath':'assets/enterprise-networks/'+ident+'.zip','enterprise':True,'layout':spec['layout'],'businessAr':spec['businessAr'],'businessEn':spec['businessEn'],'workOrders':spec['workOrders'],'departments':departments,'equipment':equipment_counts(devices),'policies':policies,'sources':[{'title':SOURCES[k][0],'url':SOURCES[k][1],'kind':SOURCES[k][2],'decision':SOURCES[k][3]} for k in spec['sources']],'limits':spec['limits'],'incident':spec['incident']}
    inventory='\n\n## أقسام الشركة وحصر الأجهزة\n\n| الموقع | القسم | VLAN | Access | الأجهزة |\n|---|---|---|---|---|\n'+ '\n'.join(f'| {d["site"]} | {d["ar"]} | {d["vlan"]} | {d["access"]} | {", ".join(d["devices"])} |' for d in departments)
    equipment_table='\n\n## الهواتف والطابعات والكاميرات — أجهزة متصلة داخل المخطط\n\nتوجد هواتف بجوار حواسيب أقسام المكتب وطابعات مشتركة للمالية وHR أو الاستقبال. الموقع الفيزيائي لا يغير VLAN الخدمة: الصوت 60 والطباعة 56 والكاميرات 57. سويتش المكتب يحمل VLAN البيانات والصوت والطباعة بمنافذ Access مستقلة، وليس هاتفًا أو طابعة مرسومة بلا وصلة.\n\n| الجهاز | الدور | القسم الفيزيائي | VLAN الخدمة | العنوان | الامتداد |\n|---|---|---|---|---|---|\n'+'\n'.join(f'| `{d["name"]}` | `{d["role"]}` | {DEPARTMENTS[d.get("placementVlan",d["vlan"])][0]} | {d["vlan"]} | `{d["ip"]}` | {d.get("extension","—")} |' for d in linux if d['role'] in ('SIP-PHONE','PRINTER','LABEL-PRINTER','CAMERA','NVR'))+'\n\nالكاميرات تبث JPEG/MJPEG اصطناعيًا على TCP/8080؛ جامع NVR في `10.1.57.20:8081` يسحب صورًا ثابتة. يسمح NVR إلى الكاميرات وIT إلى الإدارة، ويمنع خروج CCTV العام. حماية الخادم تمنع الوصول غير المخول داخل VLAN نفسها. لا تصوير أشخاص أو PoE أو RTSP/ONVIF أو ضمان تسجيل فيديو أمني.\n'
    text(folder/'EQUIPMENT.md',equipment_table)
    work='\n\n## أوامر عمل محاكاة — ليست أعمالًا منجزة لعملاء\n'+ '\n'.join('- '+task for task in spec['workOrders'])+'\n\nلكل طلب: دوّن طالب الخدمة والقسم والأثر والموافقة والإعداد السابق والتغيير والاختبار الإيجابي والسلبي وخط الرجوع ودليل التسليم. لا تضع بيانات موظفين حقيقيين.\n'
    text(folder/'README.md',readme(project,entry)+equipment_table+inventory+work)
    text(folder/'RUNBOOK.md',runbook(project))
    text(folder/'PACKET-WALK.md',packet_walk(project))
    entry['documents']={key:document_blocks((folder/name).read_text()) for key,name in {'implementation':'README.md','sources':'SOURCES.md','operations':'RUNBOOK.md','packet':'PACKET-WALK.md'}.items()}
    data(folder/'project.json',entry)
    # Keep only one current gallery image. A fallback is never called a screenshot.
    if real_capture:
        (folder/'shot1.svg').unlink(missing_ok=True)
    else:
        text(folder/'shot1.svg',diagram(topo,entry))
    with zipfile.ZipFile(ROOT/(ident+'.zip'),'w',zipfile.ZIP_DEFLATED) as archive:
        for p in sorted(folder.rglob('*')):
            if p.is_file():
                if p.name in ('shot1.png','shot1.svg') and p.name!=image_name:continue
                if p.name=='capture.json' and not real_capture:continue
                archive.write(p,ident+'/'+str(p.relative_to(folder)))
    return entry

def switch_security(site):
    return [f'/ip service set ssh disabled=no address=10.{site}.99.0/24,10.1.99.0/24',
            '/ip firewall filter add chain=input connection-state=established,related action=accept','/ip firewall filter add chain=input connection-state=invalid action=drop',
            f'/ip firewall filter add chain=input src-address=10.{site}.99.0/24 protocol=tcp dst-port=22 action=accept','/ip firewall filter add chain=input src-address=10.1.99.0/24 protocol=tcp dst-port=22 action=accept',
            f'/ip firewall filter add chain=input src-address=10.{site}.99.0/24 protocol=icmp action=accept','/ip firewall filter add chain=input src-address=10.1.99.0/24 protocol=icmp action=accept','/ip firewall filter add chain=input action=drop','/ip settings set ip-forward=no']

def acceptance(project):
    tests=[]
    def add(task,command,expected):tests.append({'task':task,'command':command,'expected':expected})
    add('سلامة الأجهزة والتوصيلات قبل التشغيل','GNS3: inspect every link; compare wiring.txt and addresses.csv','الأعداد مطابقة، كل منفذ مستخدم مرة واحدة، لا VLAN أو شبكة مكررة بين المواقع.')
    add('بعد جاهزية السويتشات والجدران: اطلب DHCP من كل VPCS','ip dhcp\nshow ip\nsave','عنوان .100–249 وبوابة القسم وDNS على بوابة القسم. العنوان الفعلي يُسجّل ولا يُفترض.')
    add('اختبر إدارة السويتش من جهاز MGMT ثم من GUEST','MGMT VPCS: ping 10.1.99.2\nGUEST VPCS: ping 10.1.99.2\nHQ-FW: /ip firewall filter print stats without-paging','الأول ينجح والثاني يفشل، مع زيادة عداد GUEST internal deny.')
    add('افصل الخروج التجريبي عن الوصول الداخلي','STAFF VPCS: ping wan.test\nGUEST VPCS: ping wan.test\nHQ-FW: /ip firewall nat print stats without-paging','يُحل الاسم إلى 198.18.255.1 وينجح للمناطق المسموحة؛ ليس اتصالًا بالإِنترنت الحقيقي.')
    if 'OPS' in project['roles']:
        add('تهيئة Linux والخدمة والاسم وTLS التجريبي','HQ-OPS: sudo cloud-init status --long\nHQ-OPS: dig app.'+project['id'].split('-')[0]+'.test\nHQ-OPS: curl --fail --insecure --max-time 5 https://10.1.40.20/','cloud-init done، وDNS يطابق خطة العناوين، وصفحة التطبيق التجريبية ظاهرة. --insecure للاستكشاف المعزول فقط؛ الإنتاج يحتاج سلسلة ثقة سليمة.')
    if 'files' in project['features']:
        add('اختبر مصادقة الملفات ثم رفض بيانات اعتماد خاطئة','Linux client in STAFF (temporarily move HQ-OPS access port AND IP, or add a separate client):\nsmbclient //10.1.40.10/company -U cvshare -c ls','نجاح بالسر المحلي الصحيح وفشل بخاطئ. عميل VPCS لا ينفذ SMB؛ لا تعتبر Ping إثبات مشاركة ملفات.')
    if project['sites']>1:
        add('تحقق من الخدمة عبر النفق قبل الفصل وبعده، لا من Ping ممنوع أصلًا','BR1-FW: /interface wireguard peers print detail without-paging\nBR1-FW: :put ([/tool fetch url="https://10.1.40.20/" src-address=10.2.10.1 check-certificate=no output=user as-value]->"data")\nBR1-FW: /interface wireguard disable wg-sites\nBR1 STAFF VPCS: ip dhcp\nBR1 STAFF VPCS: ping 198.18.255.1\nBR1-FW: :put ([/tool fetch url="https://10.1.40.20/" src-address=10.2.10.1 check-certificate=no output=user as-value]->"data")\nBR1-FW: /interface wireguard enable wg-sites','قبل الفصل يظهر محتوى APP وhandshake. أثناء الفصل يستمر DHCP والخروج التجريبي بالعنوان، ويفشل نفس طلب HTTPS الذي نجح قبل الفصل. DNS مركزي وقد يفشل. Ping إلى APP ليس بديلًا صحيحًا لأنه غير مسموح أصلًا. التقط على WAN للتحقق مستقلًا من عدم مرور خدمة الشركة نصًا واضحًا.')
    add('تحقق من السجلات قبل مسحها أو تغيير القواعد','HQ-FW: /log warning "CV controlled diagnostic"\nLog server: sudo ls -l /var/log/cv-network/\nLog server: sudo journalctl -u rsyslog --no-pager -n 30','رسالة الاختبار تصل من عنوان الجهاز. UDP syslog غير مشفر؛ ليس مسارًا مناسبًا لسجلات حساسة على إِنترنت عام.')
    if 'NMS' in project['roles']:
        add('افحص scrape حقيقي لا مجرد فتح صفحة Prometheus','HQ-OPS: curl --fail http://10.1.99.20:9090/api/v1/targets','كل target داخلي من Linux يظهر health=up بعد اكتمال التهيئة. مؤشرات RouterOS ليست مضافة؛ RouterOS يرسل Syslog فقط.')
    if 'CAMERA' in project['roles']:
        add('فحص صورة الكاميرا وتجميع NVR وعزل الضيف','HQ-OPS: curl -f http://10.1.57.10:8080/health\nHQ-OPS: curl -f http://10.1.57.20:8081/health\nHQ-NVR: curl -f http://10.1.57.10:8080/snapshot.jpg -o /tmp/frame.jpg\nHQ-NVR: sudo find -H /var/lib/cv-nvr -name "*.jpg"','صورة JPEG اصطناعية كاملة لكل كاميرا وحالة ok لكل مصدر متصل؛ اختبر منع الضيف والموظف غير المخول ومصدر كاميرا أخرى. هذا جامع صور ثابتة، لا تسجيل فيديو أو كاميرا مادية.')
    if 'SIP-PHONE' in project['roles']:
        add('سجل الهاتف البرتوكولي بحساب الموقع ثم راجع جهة الاتصال','HQ-SIP-PHONE: sudo /opt/cv-lab/register-phone.sh\nHQ-PBX: sudo asterisk -rx "pjsip show contacts"','تحدي 401 ثم REGISTER/200 وتسجيل 1001؛ الفرعان 1002 و1003 عند وجودهما. هذا عميل تسجيل SIPp وليس هاتفًا ماديًا أو إثبات صوت مسموع.')
    if 'printing' in project['features']:
        add('تسليم طابور IPP وطباعة مهمة اصطناعية ثم اختبار منع الضيف','HQ-OPS: lpstat -h 10.1.56.10:631 -p\nHQ-OPS: printf "Synthetic job\\n" > /tmp/cv-job.txt; lp -h 10.1.56.10:631 -d OFFICE -o raw -o job-hold-until=indefinite /tmp/cv-job.txt\nHQ-PRINTER: sudo find /var/spool/cups -maxdepth 1 -type f -name "d*" -exec grep -l "Synthetic job" {} +','تظهر OFFICE وتقبل المهمة وتُحفظ بياناتها في ملف spool مع حالة held المقصودة، لا completed أو طباعة ورقية. اختبر TCP/631 من Linux في VLAN30 فيفشل؛ لا ورق أو طابعة فعلية. LABELS طابور المخزن عند وجوده.')
    if 'files' in project['features']:
        add('فصل مصادقة المالية وHR رغم وجودهما على الخادم نفسه','Authorized Linux client: smbclient //10.1.40.10/finance -U cvfinance -c ls\nAuthorized Linux client: smbclient //10.1.40.10/hr -U cvfinance -c ls','الأول ينجح بكلمة المرور المحلية المشتقة والثاني يُرفض؛ حساب cvhr هو المسموح لمشاركة hr. بيانات الحسابات في ملف خاص داخل INFRA ولا تُنشر.')
    if 'VOICE-PROBE' in project['roles']:
        add('اختبر مكالمة SIPp وRTP في بيئة الاختبار فقط','HQ-PBX: sudo asterisk -rx "pjsip show endpoints"\nHQ-VOICE-PROBE: sipp 10.1.60.10:5060 -sn uac -s 600 -i 10.1.60.50 -m 1 -trace_err -trace_msg -rtp_echo\nHQ-PBX: sudo tcpdump -ni eth0 udp portrange 10000-10100','INVITE/200/ACK/BYE مكتملة. نجاح SIP وحده لا يثبت صوتًا؛ التقط RTP واستخدم عميلين صوتيين لاختبار السماع. probe endpoint يثق بعنوان /32 واحد داخل المختبر فقط؛ احذفه في الإنتاج.')
    if 'ot' in project['features']:
        add('السماح للجامع فقط إلى Modbus/TCP','HQ-HIST: python3 /opt/cv-lab/read-modbus.py\nHQ-OPS: nc -vz -w 3 10.1.70.10 502\nGUEST VPCS: ping 10.1.70.10','HIST يعرض [170,171,172,173]؛ OPS قد يعبر الجدار الشبكي كإدارة لكن host firewall يرفض 502. الضيف ممنوع. لا كتابة Modbus ولا عملية صناعية حقيقية.')
    if 'dmz' in project['features']:
        add('قارن الخدمة المنشورة من الداخل والخارج واختبر منع المنافذ الأخرى','EXT-PROBE: curl -k --fail https://portal.'+project['id'].split('-')[0]+'.test/\nHQ-OPS: dig portal.'+project['id'].split('-')[0]+'.test\nEXT-PROBE: nc -vz -w 3 203.0.113.6 22\nHQ-DMZ: nc -vz -w 3 10.1.40.10 445','HTTPS الخارجي ينجح عبر DNAT؛ الاسم الداخلي يعود 10.1.80.10. إدارة WAN وDMZ إلى SMB ممنوعتان. استعمل -k داخل المختبر فقط.')
    if 'hospitality' in project['features']:
        add('اختبر عزل ضيف HTTP قبل HotSpot الاختياري','HQ-GUEST-PROBE: curl -k --max-time 3 https://10.1.40.20/\nHQ-GUEST-PROBE: ping -c 3 198.18.255.1','خدمة الشركة تفشل والخروج التجريبي يعمل. اختبار HotSpot مرحلة منفصلة بعد تفعيله؛ لا تدّع تغطية Wi-Fi أو client isolation.')
    add('عطل مقصود واسترجاع مضبوط','Read RUNBOOK.md; export before change; break one access PVID; inspect and restore the exact original PVID.','قارن المتوقع والفعلي، وثّق السبب والإصلاح. استرجاع النسخة على مشروع جديد اختبار مستقل، ليس نجاحًا مفترضًا.')
    return tests

def packet_walk(project):
    short=project['id'].split('-')[0]
    result=f'''# تتبع الحزمة — {project['title']}

ارسم المسار واشرحه قبل تنفيذ الأوامر. العنوان الديناميكي أدناه مثال توضيحي؛ اقرأ الـlease الفعلي، ولا تفترض أن DHCP يوزع الأرقام حسب أسماء الأجهزة.

## 1. الحصول على عنوان
VPCS → منفذ Access غير موسوم → PVID القسم → Uplink موسوم 802.1Q → Core L2 → منفذ Firewall trunk → واجهة VLAN → DHCP server المحلي على Firewall.

DHCP ليس خدمة على Core، ولا نستخدم Relay لأن البوابة وخادم كل مجال على الجدار نفسه. افحص المنفذ وPVID وجدول VLAN قبل اتهام خادم DHCP.

## 2. طلب خدمة داخلية
عندما يطلب STAFF عنوانًا في شبكة مختلفة، يبحث ARP عن **البوابة** لا MAC الخادم البعيد. الطلب يمر من Access/Core إلى Firewall، فتُفحص حالة الاتصال وقاعدة السماح ثم يُوجّه إلى VLAN الخادم. لا NAT بين VLANs الداخلية. العودة تمر ببوابة الخادم وتُقبل كـestablished/related.

{'المثال: STAFF → 10.1.40.20 TCP/443 → خادم APP. بعد السماح الشبكي يجب أن تنجح حماية nftables والخدمة وTLS؛ صفحة اختبار HTTPS ليست تطبيق أعمال تجاريًا.' if 'APP' in project['roles'] else 'المثال: STAFF/ACCOUNTS → 10.1.40.10 TCP/445 → Samba. نجاح الشبكة لا يتجاوز مصادقة cvshare وصلاحيات المجلد؛ لا دليل على عمل SMB من Ping وحده.'}

## 3. ضيف مسموح له الخروج لكنه ممنوع من الإدارة
- DNS إلى بوابة VLAN30 هو **input**؛ الراوتر يطلب الاسم من INFRA عبر **output**، وليس قاعدة forward بين الضيف والخادم.
- اسم `wan.test` يعود إلى 198.18.255.1 داخل LAB-ISP. المرور المسموح إلى هذه الوجهة يخرج عبر **forward** ثم srcnat/masquerade على Firewall.
- EDGE يوجه الحزمة ولا يجري NAT ثانيًا. LAB-ISP لديه مسار عودة لشبكة WAN الخاصة بالجدار عبر EDGE.
- الطلب إلى 10.1.99.2 يطابق GUEST internal deny قبل السماح العام بالخروج؛ يجب أن يفشل، مع زيادة عداد المنع. راوتر Firewall نفسه يقبل Ping للبوابة لكن هذا لا يمنح الوصول لإدارة Core.
- الردود لاتصال قُبل سابقًا تفحص established/related أولًا؛ عند تغيير سياسة اختبر جلسة جديدة، ولا تخلط جلسة قائمة باتصال جديد.

## 4. المرور داخل VLAN واحدة
الجهازان في VLAN واحدة يتبادلان الحزم عبر السويتش دون عبور Firewall. لهذا نضيف host firewall ولا نزعم أن VLAN وحدها تمنع ضيفًا من ضيف أو تغني عن client isolation وDHCP snooping/802.1X في أجهزة إنتاج مناسبة.
'''
    if project['sites']>1:
        result+='''
## 5. طلب الفرع لخدمة المقر
BR STAFF → BR Access/Core → BR Firewall (سماح TCP/443 للخدمة) → مسار 10.1.0.0/16 على wg-sites → تشفير UDP/51820 إلى العنوان الخارجي للجدار بالمقر → BR EDGE → LAB-ISP → HQ EDGE → HQ Firewall → فك النفق وفحص forward → HQ server VLAN.

لا NAT على حمل النفق الداخلي، ولا نفترض أن handshake وحده يثبت وصول الخدمة. يجب أن تسمح قواعد المقر والفرع بالخدمة، وأن يملك كل طرف مسار عودة وallowed-address صحيحًا. الفروع تصل إلى خدمات المقر، وليست شبكة Full Mesh تسمح بكل فرع لكل فرع.

عند سقوط النفق: DHCP يبقى محليًا؛ DNS المركزي وتطبيقات المقر تعتمد على النفق، فيمكن أن تفشل الأسماء حتى مع بقاء WAN. اختبر 198.18.255.1 مباشرة، وتحقق أن route blackhole وقاعدة Internal default deny يمنعان تسرب الحركة الداخلية نصًا واضحًا إلى المزوّد.
'''
    if 'dmz' in project['features']:
        result+=f'''
## خدمة منشورة في DMZ
EXT-PROBE يحل `portal.{short}.test` من DNS المزوّد إلى 203.0.113.6، ثم TCP/443 عبر EDGE إلى WAN الجدار. DNAT يغير الوجهة إلى 10.1.80.10، وforward يسمح فقط بالخدمة المحددة، ثم nftables وNginx يطبقان حماية الخادم. العودة يعكس فيها conntrack الترجمة.

العميل الداخلي المسموح يحل الاسم إلى العنوان الداخلي (Split DNS). لا Hairpin NAT منفذ. الضيوف ممنوعون من الوجهة الداخلية حتى لو كان الاسم عامًا؛ إتاحة الموقع العام للضيوف هنا متطلب توسعة يحتاج استثناء DMZ/443 مصممًا قبل قاعدة منع الضيوف أو DNS views وHairpin متكاملين، واختبارات مستقلة.
'''
    if 'voice' in project['features']:
        result+='''
## الصوت ليس Ping ولا SIP فقط
التسجيل/إنشاء الجلسة عبر SIP ووسائط الصوت عبر RTP مساران مختلفان. PBX في VLAN60، والفرع يمر عبر النفق. ملف PJSIP يوفر حسابًا لكل موقع بمصادقة محلية، ومسار probe يثق بعنوان /32 واحد داخل المختبر فقط لاختبار SIPp. لا يُنشر UDP/5060 إلى المزوّد، ولا يوجد PSTN. اختبر INVITE/200/ACK/BYE ثم تحقق من RTP ومن السماع بعميلين؛ اختبار signalling وحده لا يثبت جودة الصوت.
'''
    if 'ot' in project['features']:
        result+='''
## مسار OT
HIST 10.1.40.30 → Firewall → TCP/502 إلى OT-SIM 10.1.70.10. حتى الإدارة الواسعة على الجدار لا تتجاوز قيد host nftables لمنفذ Modbus: مصدر واحد هو HIST. الخادم يقبل قراءة سجلات اصطناعية فقط ولا يكتب في PLC.

JUMP محطة صيانة مستقلة داخل MGMT، وليست PAM/RBAC أو بوابة وحيدة مفروضة لكل SSH في هذه النسخة. قبل مصنع فعلي يلزم اعتماد مسار الصيانة وحساباته وموافقاته وسلامة الأجهزة من المالك المختص.
'''
    result+='\n## الكاميرات والهواتف داخل المكاتب\nكل موقع يحتوي كاميرات متصلة على VLAN57 وهواتف داخل أقسام المكتب وطابعات بجوار المستخدمين. منفذ الهاتف Access/PVID60 والطابعة Access/PVID56 على سويتش القسم، بينما الحاسوب على VLAN بيانات القسم؛ ليست الوصلة إلى الحاسوب ولا محاكاة PoE أو LLDP-MED. NVR في المقر يسحب JPEG من الكاميرات على TCP/8080، ولوحة حالته TCP/8081 لـIT المقر فقط. لا وصول WAN عام من CCTV، وحماية Linux تمنع وصول كاميرا إلى خدمة كاميرا أخرى داخل VLAN نفسها.\n'
    result+='\n## مسارات الأعمال والأجهزة\nأقسام المالية والمحاسبة وHR والإدارة التنفيذية وخدمة العملاء منفصلة في VLAN20/21/22/23/24، وIT في VLAN99. يسمح التطبيق والملفات والطباعة حسب المصفوفة؛ لا وصول أفقي تلقائي بين الأقسام.\n\nطباعة IPP: عميل مخوّل → Access/Distribution/Core → Firewall → TCP/631 إلى CUPS في VLAN56 → طابور OFFICE أو LABELS → ملف spool لمهمة اصطناعية held عمدًا؛ ليس completed أو طباعة ورقية. طابور raw تجريبي للتوافق مع الفحص فقط؛ الإنتاج يحتاج IPP Everywhere/تعريف الشركة واختبار جهاز فعلي. الهاتف SIP-PHONE آلة Linux مستقلة تستعمل SIPp للمصادقة والتسجيل لدى PBX، ولا يُسمى VPCS هاتفًا.\n\nفي DMZ وOT وشبكة ضيوف الفندق، منطقة الفصل المتخصصة على ether3 للجدار، لا على Trunk الأقسام؛ إدارة سويتش هذه المنطقة على VLAN98 منفصلة. مبنى الطوابق يتضمن طبقة Distribution فعلية، والمخزن له سويتش تجميع مستقل.\n'
    return result

def readme(project,entry):
    site_table='\n'.join(f'| {s["name"]} | {s["pcCount"]} | {s["switchCount"]} | {s["publicIP"]} |' for s in project['sitePlan'])
    return f'''# {project['title']} / {project['en']}

## الصفة وحالة التحقق
نموذج محاكاة لشبكة شركة مبني على مراجع علنية؛ ليس عملًا منفذًا لعميل ولا نسخة مصدّقة لشبكة منشأة بعينها. **القبول الشامل لهذه المجموعة غير مكتمل.** الفحوص الوظيفية الأساسية، إن وُجد سجل مطابق للمصدر الحالي، مذكورة في `verification.json` ولا تثبت بقية الاختبارات أو الاعتماد الأمني. لا تُنقل نتائج المختبرات القديمة إلى هذه التصاميم. {'الصورة shot1.png لقطة فعلية من GNS3 لأجهزة متوقفة؛ لا تثبت وحدها المرور أو نجاح الخدمات.' if entry['imageName']=='shot1.png' else 'الصورة shot1.svg مخطط تصميم فاتح وليست لقطة GNS3 أو إثبات تشغيل.'}

## احتياج العمل
{project['need']}

## ما يميز هذا المشروع
{project['delta']}

## المسار والأدوار
`LAB-ISP → SITE-EDGE → SITE-FW → SITE-CORE → SITE-ACC → endpoints / servers`
- EDGE جهاز مستقل: راوتر تسليم المزوّد، مسار افتراضي ومسار إلى Firewall. ليس جدارًا وهميًا بجوار الراوتر نفسه.
- Firewall: MikroTik CHR / RouterOS {base.VERSION}، State tracking وNAT وسياسة IPv4 بين المناطق. ليس NGFW أو IPS.
- Core: تحويل Layer 2؛ بوابات VLAN على Firewall لضمان مرور الاتصال الموجّه عبر السياسة.
- Access: منافذ مستخدمين Untagged + Uplink Tagged؛ 16 مضيفًا كحد أقصى لكل سويتش. سويتشات CHR تحاكي Bridge برمجيًا، لا ASIC أو PoE.
- Linux: Ubuntu 24.04 QEMU، خدمات فعلية حسب الدور؛ تثبّت الحزم مرة في صورة أساس ثم تعمل الأدوار دون تنزيل وقت تشغيل الشبكة المعزولة.
- VPCS نقاط اختبار IP؛ ليست حواسيب Windows أو هواتف أو كاميرات فعلية.

**{entry['count']} جهازًا شاملًا جميع الأنواع**: {entry['chrCount']} CHR، {entry['linuxCount']} Linux، والباقي VPCS. لا Cisco.

| الموقع | نقاط VPCS | سويتشات Access | WAN تجريبي للجدار |
|---|---:|---:|---|
{site_table}

## الموارد
RAM المخصص للآلات ≈ {entry['ramGiB']} GiB، وتقدير أولي للمضيف ≥ {entry['recommendedRamGiB']} GiB مع هامش؛ ليس ضمان أداء أو قياسًا. شغّل مشروعًا واحدًا، ويمكنك تشغيل عينة أجهزة المستخدمين أولًا. صورة Ubuntu الأساسية 12 GiB افتراضيًا مع Linked clones؛ مساحة القرص الفعلية تنمو. CHR المجاني محدود إلى 1 Mbps upload لكل واجهة؛ لا نتائج Throughput أو MOS إنتاجية.

## تهيئة الصور ونسخة العمل الخاصة
المتطلبات: GNS3 2.2.x، QEMU، qemu-img، VPCS، openssl وgenisoimage أو xorriso، Python 3.11+ واتصال لتنزيل الصور وبناء صورة الأساس. لا حاجة لتعديل مصدر GNS3 الموجود عندك.
```bash
python3 prepare-chr.py
python3 prepare-project.py --base-only
python3 prepare-project.py
```
- صورة CHR من المورد وفق رخصته، وصورة Ubuntu الرسمية مع تحقق SHA256SUMS عبر HTTPS؛ لا نعيد توزيع أقراص المورد.
- بناء Ubuntu يستخدم QEMU user-mode NAT فقط لتنزيل الحزم، وليس ربطًا بشبكة شركتك. إصدار الحزم يتغير مع مستودعات Ubuntu؛ سجل البناء المحلي يحفظ checksum وقائمة الحزم، والنسخ الدقيقة داخل الآلة في `/var/lib/cv-base-packages.txt`.
- النسخة الجديدة تحفظ افتراضيًا في `~/GNS3/projects/enterprise-labs-v3/{project['id']}`. يمنع السكربت الكتابة في assets أو فوق مجلد موجود. المشاريع السابقة لا تُحذف.
- كلمة المرور الخاصة في `.lab-password`، وseed ISOs في `project-files/seed-disks`. **لا تنشر مجلد العمل أو الأقراص أو ISO أو `.lab-password`.** CHR يستخدم متغير `LabPassword` تعرّفه بنفسك؛ لا كلمة مرور منشورة.
- أوقف Linux بإغلاق ACPI/Shutdown أو `sudo systemctl poweroff` وانتظر انطفاءه قبل إغلاق المشروع؛ لا تقطع عملية QEMU أثناء الكتابة. ملفات الدور تُزامن قبل إعلان نهاية التهيئة، وLinux مضبوط على shutdown_signal.
- افتح **نسخة العمل الخاصة** من GNS3 المحلي، وليس ملفات الموقع العام. أسماء أقراص CD النسبية يحلها GNS3 داخل project-files. إذا نقلت المشروع إلى خادم بعيد، انقل الصور والـseed الخاص بطريقة آمنة واضبط المسارات؛ المسار الافتراضي للمساعد يفترض local compute.

## ترتيب التطبيق
1. لا تربط Cloud/NAT node بشبكة فعلية. احفظ نسخة عمل؛ المصدر العام لا يحتوي إعدادات منفّذة أو أقراصًا معدة.
2. شغّل ISP وEDGE وFW وCORE وACC أولًا. على كل CHR نظيف، عرّف `:global LabPassword "YOUR_PRIVATE_16_PLUS_CHAR_PASSWORD"` ثم طبّق **ملفه فقط** مرة واحدة من `configs/`. الملفات ليست idempotent.
3. عناوين إدارة السويتشات على VLAN 99 والـCPU port عضو Tagged. لا عنوان IP على منفذ عضو في Bridge.
4. عند وجود فروع: اقرأ المفتاح **العام فقط** بـ`/interface wireguard print detail`؛ لكل ملف `*-peer-N.rsc` عرّف `PeerKeyN` بمفتاح الطرف الآخر ثم طبقه على الجهاز المكتوب في أول سطر. لا تنسخ مفاتيح خاصة. طبّق المسارات/blackhole مع ملف القرين.
5. شغّل خوادم Linux؛ cloud-init ينفذ الدور أول مرة تلقائيًا. انتظر `cloud-init status --long` وافحص `/var/log/cloud-init-output.log`. الحساب `labadmin` وكلمته محلية؛ SSH على الخوادم مقيد بمصدر إدارة المقر. Console يبقى متاحًا.
6. شغّل VPCS وطبّق ملفاتها؛ إذا طلبت DHCP مبكرًا أعد `ip dhcp` بعد جاهزية الشبكة. اقرأ العناوين الفعلية من leases.
7. نفّذ جميع اختبارات `acceptance-tests.json` وسجّل الفعلي في `results-template.csv`. لا تغيّر `verification.json` إلى نجاح دون سجل مرتبط بالمصدر الحالي.

## الخدمات ومصفوفة الوصول
`project-spec.json` يحدد Linux roles وعناوينها، و`access-matrix.csv/json` قواعد السماح والمنع للحركة الموجّهة (forward) مع اتجاه الواجهات. الردود established/related تُقبل أولًا؛ قواعد input إلى الراوتر وDHCP/DNS المحلية موثقة في ملفات الأجهزة، وليست في مصفوفة forward. السطور في ملفات `.rsc` هي المرجع التنفيذي لترتيب القواعد.
- 10 STAFF، 20 ACCOUNTS، 30 GUEST، 40 SERVERS، 50 POS/INVENTORY، 55 IOT fixtures، 60 VOICE/CLINICAL بحسب السيناريو، 70 OT، 80 DMZ، 99 MGMT. لا تُنشأ VLAN غير مطلوبة بالموقع.
- DNS/NTP من INFRA، وSMB بمصادقة إن كانت ميزة files موجودة؛ لا AD أو Entra ID مُنفذان.
- اسم `wan.test` يعود إلى 198.18.255.1 داخل LAB-ISP فقط. عناوين 192.0.2.0/24 و203.0.113.0/24 مخصصة للتوثيق، و198.18.0.0/15 للقياس المعزول؛ ليست عناوين إِنترنت حقيقية.
- GUEST له DHCP وDNS عبر البوابة وخروج تجريبي، ويُحظر من الشبكات الخاصة. VLAN الضيوف لا تعني منع ضيف من آخر داخل VLAN؛ يلزم AP/client isolation أو تصميم L2 إضافي.
- الإدارة المحلية VLAN99 واسعة داخل **المختبر** ومحصورة بمشغّليه؛ هذه ليست RBAC كاملة. حماية الخادم nftables تقيد SSH ومنافذ الخدمات، وتمنع وصولًا غير مطلوب داخل VLAN نفسها.
- جميع Linux servers في المقر بالنسخة الأساسية؛ الفرع يعتمد على DNS وخدمات المقر عبر VPN. DHCP محلي لكن DNS المركزي ليس متاحًا إذا انقطع VPN؛ لا ندّعي استقلال خدمة الأسماء أو تطبيقات الفرع.
- Syslog/UDP514 غير مشفر، وPrometheus يراقب Linux exporters فقط. لا SNMPv3 polling أو بريد تنبيه مختبران.

## العطل التشغيلي الخاص بالمشروع
{project['incident']}

## الحدود والفجوات قبل الإنتاج
{project['limits']}

مراجعة مستقلة قبل الإنتاج تشمل: capacity sizing، توافق التطبيقات، DHCP snooping/802.1X إن دُعما، نسخ احتياطي خارج الموقع ومشفّر، مراقبة وتنبيه فعلي، جرد منافذ وأصول، شهادات TLS موثوقة، تحديثات، حسابات فردية وRBAC، IPv6 مصمم بدل تعطيله، حماية طبقة ثانية، اعتماد HA والطاقة وإجراءات السلامة عند الحاجة. انظر `RUNBOOK.md`.

## ملفات التسليم
- `{project['id']}.gns3`: الأجهزة والروابط الفعلية، لا تشغيل تلقائي شامل.
- `configs/` و`services/`: إعدادات الأجهزة والخدمات، ودليل القراءة `commands-guide.txt`؛ لا تلصق دليل المطالبات في الطرفية.
- `addresses.csv` و`wiring.txt` و`access-matrix.csv`: عناوين، توصيل طرف لطرف، وسياسة.
- `acceptance-tests.json` و`results-template.csv`: اختبارات متوقعة وقالب نتائج فارغ، لا نجاح مخترع.
- `SOURCES.md`: المصادر مع قرار التصميم وما هو رسمي وما هو رأي منتدى.
- `PACKET-WALK.md`: تتبع طلب مسموح وممنوع عبر Access/Core/Firewall وNAT أو VPN والخادم.
'''

def runbook(project):
    return f'''# تسليم وتشغيل — {project['id']}

## قبل التغيير
- احتفظ بنسخة خاصة من مجلد GNS3 كاملًا والأقراص وهو متوقف، ولا تستبدل النسخة العاملة بالمصدر العام.
- سجّل اسم الجهاز والمنفذ والإصدار والعنوان والاعتماديات ونافذة التوقف وخطة التراجع ومسؤول الموافقة.
- نفّذ `/export file=before-change` واحتفظ بتصدير نصي آمن خارج CHR؛ التصدير ليس نسخة أقراص، ولا يشمل مفاتيح VPN الخاصة افتراضيًا. لا تستخدم show-sensitive في الموقع العام.
- اختبار النسخة المعادة: مشروع منفصل وشبكة مزوّد معزولة؛ لا تشغيل عنوانين متطابقين على شبكة فعلية.

## حادث خاص
{project['incident']}

## خطوات التشخيص
1. حدّد النطاق: مستخدم واحد أم VLAN أم موقع كامل؟ اختبر من المصدر الحقيقي لا من الراوتر فقط.
2. Link/port ثم VLAN/PVID/trunk ثم العنوان/القناع/البوابة ثم ARP والمسار ومسار العودة ثم DNS ثم منفذ الخدمة ثم مصادقة التطبيق.
3. على CHR: `/interface print without-paging`، `/interface bridge vlan print without-paging`، `/ip dhcp-server lease print without-paging`، `/ip route print without-paging`، `/ip firewall filter print stats without-paging`.
4. على Linux: `ip -br address`، `ip route`، `ss -lntup`، `dig`، `journalctl`، ثم packet capture مصرح داخل المختبر فقط.
5. لا تضف any-any لتختبر. غيّر عنصرًا واحدًا ثم أعد اختبار ALLOW وDENY من مصفوفة الصلاحيات.

## عطل مقصود آمن داخل نسخة المختبر
- احفظ PVID الصحيح من configs ثم غيّر منفذ VPCS واحدًا إلى VLAN أخرى موجودة. لاحظ اختلاف DHCP وفشل الخدمة، ثم أعد PVID الصحيح واطلب lease جديدًا.
- في سيناريو الفرع: عطّل wg-sites على BR1-FW، تحقق من استمرار DHCP ومن WAN بالعنوان لا الاسم، ومن فشل التطبيق دون مسار نص واضح بديل، ثم أعد تفعيل النفق.
- لا تحقن حلقات L2 أو هجومًا أو فصل OT على شبكة تشغيلية.

## النسخ والاسترجاع
- Linux: احفظ إعدادات `/etc` اللازمة والبيانات والنسخ المشفرة خارج VM؛ خدمات الاختبار ليست خطة Backup إنتاجية.
- استرجع على نسخة مشروع جديدة، طبّق تصديرات نظيفة، وأنشئ مفاتيح WireGuard جديدة ثم حدّث public keys للأقران. افحص صلاحيات SMB وTLS والسجلات.
- RPO/RTO قيَم يتفق عليها مالك العمل؛ لا أرقام ضمان في هذا المختبر. قِس زمن العودة وسجّل النتيجة في results-template.csv.

## نقاط الفشل غير المعالجة
EDGE وFW وCORE منفردة بكل موقع وخادم DNS أساسي واحد؛ لا ندّعي HA أو ازدواج WAN. تعطل أي منها له أثر معلوم ويحتاج استبدالًا/استرجاعًا. إضافة HA تستلزم أجهزة وروابط ومزامنة جلسات ومزودين واختبار failover مستقلًا، لا مجرد رسم جهاز ثان.

## إثبات التعلم
سجّل المتوقع/الفعلي وسبب الفشل والإصلاح ولقطات حقيقية من Console وGNS3. لا تستبدل المخطط برسالة نجاح عامة. أكمل شرح packet walk: كيف ينتقل طلب المستخدم إلى الخدمة ولماذا يُسمح به وتُرفض حركة أخرى.
'''

def diagram(topo,entry):
    nodes=topo['topology']['nodes'];names={n['node_id']:n for n in nodes};pad=100
    minx=min(n['x'] for n in nodes)-pad;miny=min(n['y'] for n in nodes)-pad
    width=max(n['x'] for n in nodes)-minx+pad;height=max(n['y'] for n in nodes)-miny+pad
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{minx} {miny} {width} {height}" role="img" aria-labelledby="title desc"><title id="title">{esc(entry["en"])}</title><desc id="desc">Design diagram, not a GNS3 screenshot. {entry["count"]} connected nodes. Runtime unverified.</desc><rect x="{minx}" y="{miny}" width="{width}" height="{height}" fill="#f8fafc"/>',f'<text x="{minx+20}" y="{miny+30}" font-family="sans-serif" font-size="18" fill="#0f172a">{esc(entry["en"])} | {entry["count"]} nodes | DESIGN / NOT RUN EVIDENCE</text>']
    for link in topo['topology']['links']:
        a,b=[names[e['node_id']] for e in link['nodes']]
        parts.append(f'<path d="M{a["x"]} {a["y"]} L{b["x"]} {b["y"]}" stroke="#94a3b8" stroke-width="1.6" fill="none"/>')
    for n in nodes:
        color='#dbeafe' if n['node_type']=='vpcs' else '#ccfbf1' if 'CORE' in n['name'] or 'ACC' in n['name'] else '#fef3c7'
        parts.append(f'<rect x="{n["x"]-44}" y="{n["y"]-19}" width="88" height="38" rx="8" fill="{color}" stroke="#475569"/><text x="{n["x"]}" y="{n["y"]+4}" text-anchor="middle" font-family="monospace" font-size="9" fill="#0f172a">{esc(n["name"])}</text>')
    return ''.join(parts)+'</svg>\n'

def display_number(project):
    """CV ranks: strongest business scenario is 1; stable source IDs are unchanged."""
    number=project['number']
    return 13-number if 1<=number<=12 else number


def cards(entries):
    result=[]
    # Keep the user's campus lab last; rank the twelve business scenarios by size.
    for p in sorted(entries,key=lambda p:(p['number']==13,-p['count'],-p['number'])):
        path=p['assetPath'];image_name=p['imageName']
        image_alt=('لقطة فعلية من GNS3 — أجهزة متوقفة — ' if image_name=='shot1.png' else 'مخطط تصميم فاتح — ليس لقطة تشغيل — ')+p['title']
        image_note='لقطة فعلية من GNS3 والأجهزة متوقفة؛ فتح المخطط لا يثبت نجاح الاختبارات. انقر للتكبير.' if image_name=='shot1.png' else 'مخطط تصميم فاتح، وليس لقطة GNS3 أو دليل تشغيل. انقر للتكبير.'
        packet_tracer=p.get('platform')=='packet-tracer'
        campus=p.get('labType')=='campus-ospf'
        if packet_tracer:
            image_alt='صورة شبكة Packet Tracer مقدمة من المستخدم — '+p['title']
            image_note='قص من صورة Packet Tracer التي قدمها المستخدم، وليس لقطة تشغيل جديدة. انقر للتكبير.'
        badges=''.join('<span class="tag">'+esc(label)+'</span>' for label in (('CCNA','HR') if packet_tracer or campus else [DEPARTMENTS[v][0] for v in (20,21,22,23,99,24)]))
        equipment_html=(f'''<p class="network-equipment-summary">☎️ {p['equipment']['phones']} هواتف شبكة · 🖨️ {p['equipment']['printers']} طابعات · 📹 {p['equipment']['cameras']} كاميرات · {p['equipment']['nvr']} NVR</p>
        <p class="sub">الهواتف والطابعات موزعة داخل المكاتب ومتّصلة بمنافذ فعلية؛ الكاميرات وNVR في شبكة CCTV منفصلة.</p>''' if not (packet_tracer or campus) else '<p class="network-equipment-summary">راوتران · سويتشان · ثمانية حواسيب · أربع VLANs</p>')
        platform_meta='Packet Tracer / Cisco IOS' if packet_tracer else '4 CHR / 8 VPCS' if campus else str(p['linuxCount'])+' Linux'
        download_label='تحميل مشروع Packet Tracer' if packet_tracer else 'تحميل مشروع GNS3'
        image_link_label='فتح صورة الشبكة' if packet_tracer else 'فتح الصورة الأصلية'
        state=f'نجح {len(p["verification"].get("checks",[]))} فحصًا أساسيًا · القبول الشامل غير مكتمل' if p['verification'].get('basicChecksPassed') else 'إعدادات جاهزة · القبول التشغيلي غير مثبت'
        shots=esc(json.dumps([{'src':path+'/'+image_name,'alt':image_alt}],ensure_ascii=False))
        tags=''.join('<span class="tag" dir="ltr" data-no-translate>'+esc(t)+'</span>' for t in p['skills'])
        result.append(f'''      <article class="card network-card enterprise-card" data-network-count="{p['count']}" data-network-display-number="{display_number(p)}" data-network-platform="{p.get('platform','gns3')}" data-network-kind="{p.get('labType','business')}" data-network-language lang="ar" dir="rtl" id="enterprise-{p['number']:02d}" aria-labelledby="enterprise-title-{p['number']}">
        <div class="top"><div class="icon network-step" aria-hidden="true" data-no-translate>{display_number(p)}</div><div><h3 id="enterprise-title-{p['number']}">{esc(p['title'])}</h3><div class="sub">{esc(p['businessAr'])}</div></div></div>
        <p>{esc(p['description'])}</p>
        <div class="network-role-badges">{badges}</div>
        {equipment_html}
        <div class="card-slider network-gallery"><button type="button" class="card-slider-btn card-slider-prev" aria-label="الصورة السابقة" hidden>❯</button><img src="{path}/{image_name}" alt="{esc(image_alt)}" class="card-slider-img" loading="lazy" data-shots='{shots}' width="{p['imageWidth']}" height="{p['imageHeight']}"><button type="button" class="card-slider-btn card-slider-next" aria-label="الصورة التالية" hidden>❮</button><div class="card-slider-counter" dir="ltr" hidden>1 / 1</div></div>
        <p class="network-image-note">{image_note}</p>
        <div class="network-meta"><span>{p['count']} جهازًا · {platform_meta}</span><span>{state}</span></div>
        <p class="network-delta"><strong>المهارة العملية:</strong> {esc(p['delta'])}</p>
        <div class="tags">{tags}</div>
        <div class="network-actions"><a class="btn btn-p" href="{path}/commands-guide.txt" data-network-open="{p['id']}">التصميم والصلاحيات والأوامر</a><a class="btn btn-o" href="{p['downloadPath']}" download>{download_label}</a></div>
        <div class="network-media-links"><a class="link" href="{path}/{image_name}" target="_blank" rel="noopener">{image_link_label}</a><a class="link" href="{path}/README.md" data-network-document="implementation" data-project="{p['id']}" target="_blank" rel="noopener">دليل التنفيذ</a><a class="link" href="{path}/SOURCES.md" data-network-document="sources" data-project="{p['id']}" target="_blank" rel="noopener">المراجع وقرارات التصميم</a><a class="link" href="{path}/RUNBOOK.md" data-network-document="operations" data-project="{p['id']}" target="_blank" rel="noopener">التشخيص والتسليم</a></div>
      </article>''')
    return f'''      <!-- ENTERPRISE NETWORKS START (generated) -->
      <div class="subgroup" id="enterprise-networks" lang="ar" dir="rtl"><h3>🏢 شبكات الشركات — سيناريوهات عملية</h3><span class="cnt">{len(entries)} مشروع شبكة</span><div class="line"></div></div>
'''+ '\n'.join(result)+'\n      <!-- ENTERPRISE NETWORKS END -->\n'

def update_page(source,entries):
    source=base.remove_legacy_section(source)
    start='      <!-- ENTERPRISE NETWORKS START (generated) -->';end='      <!-- ENTERPRISE NETWORKS END -->\n'
    block=cards(entries)
    if start in source:
        a=source.index(start);b=source.index(end,a)+len(end);source=source[:a]+block+source[b:]
    else:
        marker='      <div class="subgroup reveal">\n        <h3 data-i18n="grp_personal">'
        if marker not in source:raise ValueError('Business project insertion marker not found')
        source=source.replace(marker,block+'\n'+marker,1)
    if '<script src="enterprise-data.js"></script>' not in source:
        source=source.replace('<script src="network-projects.js"></script>','<script src="enterprise-data.js"></script>\n<script src="network-projects.js"></script>')
    if '<script src="network-i18n.js"></script>' not in source:
        source=source.replace('<script src="network-projects.js"></script>','<script src="network-i18n.js"></script>\n<script src="network-projects.js"></script>')
    return source


def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    entries=[build(n,s) for n,s in enumerate(SPECS,1)]
    from campus_ospf_project import build as build_campus
    entries.append(build_campus())
    data(ROOT/'manifest.json',entries)
    summaries=[{k:p[k] for k in ('id','number','title','assetPath','downloadPath','enterprise','count')} | {'detailedDataPath':p['assetPath']+'/project.json'} for p in entries]
    text(SITE/'enterprise-data.js','// Lightweight index; per-project details load only when requested.\nwindow.ENTERPRISE_NETWORK_PROJECTS = '+json.dumps(summaries,ensure_ascii=False)+';\n')
    text(ROOT/'RESEARCH.md','''# منهج البحث وحدوده

- تمت مراجعة محتوى مراجع الموردين والمشروعات الرسمية وملخصات منشورات NIST، ومحتوى ثلاثة نقاشات MikroTik علنية وإجابات Network Engineering المذكورة أدناه. لم تُراجع كل صفحة من كل معيار أو كل شبكة منشأة حقيقية.
- هذه سيناريوهات تركيبية مبنية على أنماط منشورة؛ لا ندّعي أنها الشبكة الفعلية الكاملة لمؤسسة مسماة، أو أن آراء المنتديات أفضل ممارسة معتمدة.
- Reddit أعاد HTTP 403. صفحة Telegram العلنية التي أمكن طلبها أعادت صفحة تواصل بلا محتوى نقاش؛ لم نصل لمجموعات خاصة أو نستخدمها مصدرًا. لا يوجد ادعاء بحث شامل لكل الإِنترنت.
- رابط CISA الأول أعاد 404، وصفحة PCI أعادت قائمة أسئلة بلا المقال المطلوب؛ استُبعدا بدل الاستشهاد بمحتوى لم يُقرأ. صفحة Samba wiki أعادت 429؛ استُخدم توثيق Ubuntu المتاح بدلًا منها.
- فُصل التوثيق التنفيذي لـRouterOS عن مراجع التصميم لـOPNsense/Netgate؛ لم تُنسخ أوامر منتج إلى منتج آخر. كل المشاريع الحالية تعمل داخل GNS3 دون Cisco. المشروع 13 إعادة تنفيذ كاملة لشبكة المستخدم باستخدام CHR وVPCS؛ مواد Packet Tracer السابقة محفوظة خصوصيًا ولا تُعد أدلة GNS3.
- NIST مرجع رسمي للمبادئ والمخاطر، وليس تصديقًا على المختبر أو إثبات امتثال. المثال الصناعي لا يثبت سلامة عملية تشغيلية.
- ملفات المصدر والمخططات والاختبارات المتوقعة ليست دليل تشغيل. لا تنطبق سجلات اختبار المختبرات القديمة على هذه المجموعة.

'''+research_markdown(list(SOURCES)))
    index=SITE/'index.html';index.write_text(update_page(index.read_text(),entries))
    print('Generated enterprise projects:',[(e['id'],e['count'],e['ramGiB']) for e in entries])

if __name__=='__main__':main()
