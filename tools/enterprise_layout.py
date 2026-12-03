"""Department-aware allocation and genuinely different site/floor/zone geometries."""
from collections import Counter
from functools import lru_cache
import itertools,math
from enterprise_specs import ROLE_VLANS,VLAN_NAMES,DEPARTMENTS
from enterprise_equipment import equipment_hosts,BASE_PC_COUNTS

def endpoint_vlans(spec,site):
    if site==1:return [v for v in spec['vlans'] if v!=56]
    return [v for v in spec['vlans'] if v not in (20,21,22,23,56)]

def roles_at(spec,site):return [r for r in spec['roles'] if r!='EXT-PROBE'] if site==1 else ['PRINTER','SIP-PHONE','CAMERA']

def hosts_for(spec,site,count):
    prefix='HQ' if site==1 else f'BR{site-1}';vlans=endpoint_vlans(spec,site);counters=Counter();hosts=[]
    for index in range(count):
        vlan=vlans[index%len(vlans)];counters[vlan]+=1
        # These are explicitly workstation connectivity fixtures, not fake telephones/printers.
        hosts.append({'name':f'{prefix}-{VLAN_NAMES[vlan]}-PC{counters[vlan]:02d}','kind':'pc','vlan':vlan,'department':DEPARTMENTS[vlan][1]})
    for role in roles_at(spec,site):hosts.append({'name':prefix+'-'+role,'kind':'linux','role':role,'vlan':ROLE_VLANS[role],'department':DEPARTMENTS[ROLE_VLANS[role]][1]})
    return equipment_hosts(spec,site,hosts,vlans)

def groups_for(spec,site,count):
    hosts=hosts_for(spec,site,count);groups=[]
    for vlan in sorted({h['placementVlan'] for h in hosts}):
        members=[h for h in hosts if h['placementVlan']==vlan]
        members.sort(key=lambda h:0 if h.get('role')=='SIP-PHONE' else 1 if h.get('role') in ('PRINTER','LABEL-PRINTER') else 2)
        # A dedicated server/department access domain, never random mixing to inflate numbers.
        for start in range(0,len(members),16):groups.append(members[start:start+16])
    return groups

def extra_switches(spec,site):
    return 2 if spec['layout']=='floors' and site==1 else 1 if spec['layout']=='warehouse' and site==2 else 0

def allocate(spec):
    if spec.get('revision')=='business-v3':
        counts=BASE_PC_COUNTS[spec['equipmentIndex']]
        switches=tuple(len(groups_for(spec,s,c)) for s,c in enumerate(counts,1))
        spec['count']=1+3*spec['sites']+sum(extra_switches(spec,s)+len(hosts_for(spec,s,c))+sw for s,c,sw in zip(range(1,spec['sites']+1),counts,switches))+int('EXT-PROBE' in spec['roles'])
        return counts,switches
    n=spec['sites'];fixed=sum(extra_switches(spec,s) for s in range(1,n+1))+1+3*n+sum(len(roles_at(spec,s)) for s in range(1,n+1))+int('EXT-PROBE' in spec['roles']);minimum=[len(endpoint_vlans(spec,s)) for s in range(1,n+1)]
    @lru_cache(None)
    def switches(site,count):return len(groups_for(spec,site,count))
    weights=[2]+[1]*(n-1);best=None
    for pc in range(max(sum(minimum),spec['count']-fixed-75),spec['count']-fixed):
        counts=minimum[:]
        for _ in range(pc-sum(counts)):
            i=min(range(n),key=lambda i:counts[i]/weights[i]);counts[i]+=1
        variants=[tuple(counts)]
        if n>1:
            for shifts in itertools.product(range(-4,5),repeat=n-1):
                candidate=tuple(counts[i]+shifts[i] for i in range(n-1))+(counts[-1]-sum(shifts),)
                if all(a>=b for a,b in zip(candidate,minimum)):variants.append(candidate)
        for counts in set(variants):
            sw=tuple(switches(i+1,c) for i,c in enumerate(counts))
            if fixed+pc+sum(sw)!=spec['count']:continue
            score=sum(abs(c-pc*w/sum(weights)) for c,w in zip(counts,weights))
            candidate=(score,counts,sw)
            if best is None or candidate<best:best=candidate
    if best is None:raise ValueError('Cannot allocate department-aware total: '+spec['slug'])
    return best[1],best[2]

def site_center(spec,site):
    layout=spec['layout'];n=spec['sites']
    if n==1:return (0,0)
    if layout in ('regional','msp'):return ((0,-400) if site==1 else ((-2600,700) if site==2 else (2600,700)))
    if layout in ('retail','warehouse'):return ((-1800,-200) if site==1 else (2200,500))
    if layout=='it-ot':return ((-2000,0) if site==1 else (2200,-300))
    if layout=='clinic':return ((-1900,-400) if site==1 else (2100,400))
    return ((site-1-(n-1)/2)*4200,0)

def group_position(spec,site,index,group):
    cx,cy=site_center(spec,site);layout=spec['layout'];vlan=group[0]['vlan']
    if vlan==80:return cx-1900,cy-500
    if layout=='floors':return cx+(index%4-1.5)*850,cy+350+(index//4)*720
    if layout=='it-ot' and vlan==70:return cx+1900,cy+600
    if layout=='hotel':return cx+(index%2-.5)*1250,cy+350+(index//2)*650
    if layout=='warehouse' and vlan in (50,55,56):return cx+1800,cy+300+([50,55,56].index(vlan))*600
    if layout=='pods':return cx+(index%4-1.5)*850,cy+350+(index//4)*700
    if layout=='clinic':return cx+(index%2-.5)*1300,cy+350+(index//2)*650
    if layout=='confidential':return cx+(index%3-1)*850,cy+400+(index//3)*760
    if layout in ('regional','msp'):return cx+(index%3-1)*900,cy+400+(index//3)*680
    if layout=='dmz':return cx+(index%4-1.5)*900,cy+350+(index//4)*720
    return cx+(index%3-1)*900,cy+350+(index//3)*700

def host_position(x,y,index):return x+(index%4-1.5)*155,y+155+(index//4)*95

def zone_svg(label,detail='',width=800,height=640):
    import html
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}"><rect x="2" y="2" width="{width-4}" height="{height-4}" rx="20" fill="#edf5fb" fill-opacity="0.45" stroke="#b8cadb" stroke-width="2"/><text x="18" y="30" fill="#253953" font-family="sans-serif" font-size="22">{html.escape(label)}</text><text x="18" y="60" fill="#075985" font-family="sans-serif" font-size="18">{html.escape(detail)}</text></svg>'
