"""Physical office equipment: separate guests/ports, not renamed VPCS or decorative icons."""
from enterprise_specs import VLAN_NAMES

BASE_PC_COUNTS = [(15,),(25,),(17,9),(22,11),(33,16),(72,),(52,26),(60,30),(71,35),(59,29,29),(101,50),(77,38,38)]
OFFICE_VLANS=(10,20,21,22,23,24,99)
PHONE_NAMES={10:'SALES',20:'FINANCE',21:'ACCT',22:'HR',23:'EXEC',24:'SERVICE',99:'IT'}

def equipment_hosts(spec,site,hosts,endpoint_vlans):
    prefix='HQ' if site==1 else f'BR{site-1}'
    office=[v for v in OFFICE_VLANS if v in endpoint_vlans]
    for h in hosts:
        h['placementVlan']=h['vlan']
        if h.get('role')=='SIP-PHONE':
            h.update(placementVlan=24 if 24 in office else office[0],extension=1000+site)
        elif h.get('role')=='PRINTER':h['placementVlan']=20 if 20 in office else office[0]
        elif h.get('role')=='CAMERA':h.update(name=prefix+'-CAMERA-ENTRY',host=10,cameraLabel=prefix+' entrance')
    for vlan in office:
        if vlan==(24 if 24 in office else office[0]):continue
        hosts.append({'name':prefix+'-PHONE-'+PHONE_NAMES[vlan],'kind':'linux','role':'SIP-PHONE','vlan':60,'placementVlan':vlan,'host':60+office.index(vlan),'extension':1000+site*100+vlan})
    place=22 if 22 in office else (24 if 24 in office else office[0])
    hosts.append({'name':prefix+'-PRINTER-'+('HR' if place==22 else 'OFFICE'),'kind':'linux','role':'PRINTER','vlan':56,'placementVlan':place,'host':12})
    hosts.append({'name':prefix+'-CAMERA-HALL','kind':'linux','role':'CAMERA','vlan':57,'placementVlan':57,'host':11,'cameraLabel':prefix+' corridor'})
    if spec['layout']=='floors' and site==1:
        hosts.append({'name':prefix+'-CAMERA-FLOOR2','kind':'linux','role':'CAMERA','vlan':57,'placementVlan':57,'host':12,'cameraLabel':prefix+' second floor'})
    for h in hosts:h.setdefault('placementVlan',h['vlan'])
    return hosts

def equipment_counts(devices):
    return {'phones':sum(d.get('role')=='SIP-PHONE' for d in devices),
            'printers':sum(d.get('role') in ('PRINTER','LABEL-PRINTER') for d in devices),
            'cameras':sum(d.get('role')=='CAMERA' for d in devices),
            'nvr':sum(d.get('role')=='NVR' for d in devices)}
