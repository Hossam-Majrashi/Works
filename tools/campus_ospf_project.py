"""Reconstruct the user's two-building topology as a real isolated GNS3/CHR/VPCS lab."""
from pathlib import Path
import csv
import hashlib
import importlib.util
import json
import shutil
import uuid
import zipfile
from network_documents import blocks
from network_command_guide import build_guide, render_text, REFERENCE, REFERENCE_NOTES

SITE = Path(__file__).resolve().parents[1]
ID = 'e13-campus-ospf'
FOLDER = SITE / 'assets' / ('network-' + ID)
IMAGE = 'chr-7.20.4.img'
PCS = [
    ('PC1','S1',1,10,'192.168.10.10',24,'192.168.10.1',-690,-30),
    ('PC2','S1',5,10,'192.168.10.20',24,'192.168.10.1',-650,-260),
    ('PC3','S1',23,20,'192.168.20.10',24,'192.168.20.1',-690,350),
    ('PC4','S1',24,20,'192.168.20.20',24,'192.168.20.1',-570,540),
    ('PC5','S2',5,30,'192.168.30.28',27,'192.168.30.1',650,-30),
    ('PC6','S2',1,30,'192.168.30.29',27,'192.168.30.1',640,-260),
    ('PC7','S2',23,40,'192.168.40.30',26,'192.168.40.1',680,350),
    ('PC8','S2',24,40,'192.168.40.33',26,'192.168.40.1',600,540),
]
SUBNETS = [(10,'192.168.10.0/24','192.168.10.1','CCNA'),(20,'192.168.20.0/24','192.168.20.1','HR'),(30,'192.168.30.0/27','192.168.30.1','CCNA'),(40,'192.168.40.0/26','192.168.40.1','HR')]


def uid(value):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'hossam-campus-ospf/gns3-v2/' + value))


def save(name, content):
    path = FOLDER / name; path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + '\n' if isinstance(content, (list, dict)) else content, encoding='utf-8')


def build():
    FOLDER.mkdir(parents=True, exist_ok=True)
    loader = importlib.util.spec_from_file_location('campus_base', SITE/'tools/build-network-projects.py')
    base = importlib.util.module_from_spec(loader); loader.loader.exec_module(base)
    nodes=[]; links=[]; drawings=[]; configs={}; devices=[]
    def node(name, kind, x, y, adapters):
        pc = kind == 'pc'
        label = name + ('\n' + next(p[4]+'/'+str(p[5]) for p in PCS if p[0]==name) if pc else '')
        n = {'node_id':uid(name),'name':name,'node_type':'vpcs' if pc else 'qemu','compute_id':'local','console_type':'telnet','console_auto_start':False,'x':x,'y':y,'z':1,
             'symbol':':/symbols/vpcs_guest.svg' if pc else ':/symbols/ethernet_switch.svg' if kind=='switch' else ':/symbols/router.svg',
             'port_name_format':'eth{port0}' if pc else 'ether{port1}',
             'label':{'text':label,'x':-40,'y':-62 if pc else -34,'rotation':0,'style':'font-family: TypeWriter;font-size: 16.0;font-weight: bold;fill: #17233d;fill-opacity: 1.0;'},
             'properties':{'startup_script':''} if pc else {'qemu_path':'qemu-system-x86_64','hda_disk_image':IMAGE,'hda_disk_interface':'virtio','ram':256,'cpus':1,'adapters':adapters,'adapter_type':'virtio-net-pci','platform':'x86_64','linked_clone':True,'boot_priority':'c','options':'','process_priority':'normal','mac_address':f'02:13:00:{["R1","R2","S1","S2"].index(name)+1:02x}:00:00','on_close':'power_off','usage':'Fresh CHR / RouterOS 7.20.4. Apply the matching RSC once through Console; no Cisco IOS syntax.'}}
        nodes.append(n); devices.append({'name':name,'kind':kind,'file':f'configs/{name}.'+('vpc' if pc else 'rsc')})
        return n
    byname={name:node(name,kind,x,y,adapters) for name,kind,x,y,adapters in [('R1','router',-180,-160,2),('R2','router',180,-160,2),('S1','switch',-320,90,26),('S2','switch',320,90,26)]}
    def connect(a, ap, b, bp):
        links.append({'link_id':uid(a+str(ap)+b+str(bp)),'nodes':[{'node_id':byname[a]['node_id'],'adapter_number':ap-1,'port_number':0},{'node_id':byname[b]['node_id'],'adapter_number':bp-1,'port_number':0}]})
    connect('R1',2,'R2',2);connect('R1',1,'S1',25);connect('R2',1,'S2',25)
    for pc, sw, port, vlan, ip, prefix, gw, x, y in PCS:
        byname[pc]=node(pc,'pc',x,y,1)
        connect(sw,port,pc,1)
        commands=f'set pcname {pc}\nip {ip}/{prefix} {gw}\nsave\n'
        configs[pc]=commands;byname[pc]['properties']['startup_script']=commands
    for number in (1,2):
        name='R'+str(number); vlans=(10,20) if number==1 else (30,40)
        c=base.base_config(name)+['/system note set show-at-login=yes note="Unauthorized Access Prohibited"','/ip settings set ip-forward=yes']
        for vlan, subnet, gw, _ in SUBNETS:
            if vlan in vlans:c += [f'/interface vlan add name=vlan{vlan} interface=ether1 vlan-id={vlan}',f'/ip address add address={gw}/{subnet.split("/")[1]} interface=vlan{vlan}']
        c += [f'/ip address add address=192.168.50.{number}/24 interface=ether2',
              f'/routing ospf instance add name=ospf-v2 version=2 router-id=192.168.50.{number}',
              '/routing ospf area add name=backbone instance=ospf-v2 area-id=0.0.0.0',
              '/routing ospf interface-template add area=backbone interfaces=ether2 networks=192.168.50.0/24 type=broadcast']
        for vlan, subnet, _, _ in SUBNETS:
            if vlan in vlans:c.append(f'/routing ospf interface-template add area=backbone interfaces=vlan{vlan} networks={subnet} passive')
        c += ['/ip firewall filter add chain=input connection-state=established,related action=accept',
              '/ip firewall filter add chain=input connection-state=invalid action=drop',
              f'/ip firewall filter add chain=input in-interface=ether2 src-address=192.168.50.{3-number} protocol=ospf action=accept comment="OSPF peer"',
              '/ip firewall filter add chain=input protocol=icmp src-address=192.168.0.0/16 action=accept comment="Isolated lab diagnostics"',
              '/ip firewall filter add chain=input action=drop comment="No network administration; use serial Console"',
              '# No forward ACL: all four VLANs may route to each other. No NAT or default route.',
              '/routing ospf neighbor print detail without-paging','/ip route print detail without-paging']
        configs[name]='\n'.join(c)+'\n'
        name='S'+str(number); a,b=vlans
        c=base.base_config(name)+['/system note set show-at-login=yes note="Unauthorized Access Prohibited"','/ip settings set ip-forward=no',
            '/interface bridge add name=br-lab protocol-mode=rstp vlan-filtering=no',
            '/interface bridge port add bridge=br-lab interface=ether25 frame-types=admit-only-vlan-tagged ingress-filtering=yes']
        for port in [1,2,3,4,5,23,24]:
            c.append(f'/interface bridge port add bridge=br-lab interface=ether{port} pvid={a if port<=5 else b} frame-types=admit-only-untagged-and-priority-tagged ingress-filtering=yes edge=yes bpdu-guard=yes')
        c += [f'/interface bridge vlan add bridge=br-lab vlan-ids={a} tagged=ether25 untagged=ether1,ether2,ether3,ether4,ether5',
              f'/interface bridge vlan add bridge=br-lab vlan-ids={b} tagged=ether25 untagged=ether23,ether24',
              '/interface bridge set br-lab vlan-filtering=yes']
        for port in [2,3,4]+list(range(6,23))+[26]:c.append(f'/interface ethernet set ether{port} disabled=yes')
        c += ['/interface bridge port print detail without-paging','/interface bridge vlan print detail without-paging']
        configs[name]='\n'.join(c)+'\n'
    def drawing(key,x,y,width,height,inner):
        drawings.append({'drawing_id':uid('drawing/'+key),'x':x,'y':y,'z':-2,'rotation':0,'svg':f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">{inner}</svg>'})
    for vlan,subnet,gw,department in SUBNETS:
        x=-830 if vlan<30 else 410;y=-390 if vlan in (10,30) else 250
        color='#dceaff' if vlan in (10,30) else '#d1fae5'
        drawing(str(vlan),x,y,470,450,f'<ellipse cx="235" cy="225" rx="230" ry="218" fill="{color}" stroke="#879cb5" stroke-width="2"/><text x="235" y="43" font-family="sans-serif" font-size="22" font-weight="bold" text-anchor="middle" fill="#16263e">{department} | VLAN {vlan}</text><text x="235" y="70" font-family="sans-serif" font-size="18" text-anchor="middle" fill="#16263e">{subnet} | GW {gw}</text>')
    drawing('heading',-840,-530,1730,90,'<text x="865" y="35" text-anchor="middle" font-family="sans-serif" font-size="28" font-weight="bold" fill="#17233d">13 | Two Buildings | VLANs + OSPF Area 0</text><text x="865" y="68" text-anchor="middle" font-family="sans-serif" font-size="20" fill="#334155">GNS3 | 4 MikroTik CHR + 8 VPCS | isolated IPv4 lab</text>')
    drawing('transit',-150,-265,350,70,'<text x="175" y="25" text-anchor="middle" font-family="sans-serif" font-size="19" fill="#16263e">192.168.50.0/24</text><text x="175" y="52" text-anchor="middle" font-family="sans-serif" font-size="18" fill="#16263e">R1 .1 / R2 .2 | routed, not trunk</text>')
    for number,x in [(1,-460),(2,290)]:
        drawing('trunk'+str(number),x,-10,220,60,f'<text x="110" y="25" text-anchor="middle" font-family="sans-serif" font-size="18" fill="#16263e">802.1Q trunk</text><text x="110" y="48" text-anchor="middle" font-family="sans-serif" font-size="18" fill="#16263e">VLANs {"10 / 20" if number==1 else "30 / 40"}</text>')
    drawing('buildingA',-780,750,420,50,'<text x="210" y="30" text-anchor="middle" font-family="sans-serif" font-size="25" font-weight="bold" fill="#17233d">Building A</text>')
    drawing('buildingB',460,750,420,50,'<text x="210" y="30" text-anchor="middle" font-family="sans-serif" font-size="25" font-weight="bold" fill="#17233d">Building B</text>')
    topology={'project_id':uid('project'),'name':ID+'-gns3-v2','type':'topology','revision':9,'version':'2.2.61','auto_start':False,'auto_close':True,'auto_open':False,'scene_width':2200,'scene_height':1800,'zoom':80,'show_interface_labels':True,'topology':{'nodes':nodes,'links':links,'drawings':drawings,'computes':[]}}
    source_sha=hashlib.sha256(json.dumps({'topology':topology,'configs':configs,'linux':[]},sort_keys=True).encode()).hexdigest()
    verification={'passed':False,'basicChecksPassed':False,'checks':[],'sourceSha256':source_sha,'scope':'GNS3 source prepared; no runtime evidence imported from Packet Tracer or other projects.'}
    if (FOLDER/'verification.json').exists():
        previous=json.loads((FOLDER/'verification.json').read_text())
        if previous.get('sourceSha256')==source_sha:verification=previous
    capture={}
    if (FOLDER/'capture.json').exists():capture=json.loads((FOLDER/'capture.json').read_text())
    actual=(FOLDER/'shot1.png').is_file() and capture.get('sourceSha256')==source_sha and capture.get('kind')=='actual-application-window' and capture.get('renderedNodeCount')==12 and capture.get('visibleSceneSamples',0)>=10
    tests=[
        {'task':'فحص VLANs وTrunk على السويتشين','command':'/interface bridge port print detail without-paging\n/interface bridge vlan print detail without-paging','expected':'S1 يربط VLANs 10 و20 وS2 يربط 30 و40؛ ether25 هو Trunk الموسوم، ومنافذ الحواسيب Access بحسب الجدول.'},
        {'task':'فحص عناوين الحواسيب الثابتة والبوابات','command':'show ip','expected':'العنوان والقناع والبوابة يطابقون pc-addresses.csv على الحواسيب الثمانية؛ لا DHCP.'},
        {'task':'جيرة OSPF بين R1 وR2','command':'/routing ospf neighbor print detail without-paging','expected':'جار واحد بحالة Full على ether2 في كل راوتر بعد التقارب؛ واجهات VLANs سلبية ولا تكوّن جيرة مع الحواسيب.'},
        {'task':'تعلم الشبكات البعيدة عبر OSPF','command':'/ip route print detail without-paging','expected':'R1 يتعلم 192.168.30.0/27 و192.168.40.0/26؛ R2 يتعلم 192.168.10.0/24 و192.168.20.0/24 ديناميكيًا. لا مسارات ثابتة بديلة.'},
        {'task':'اتصال داخل VLAN 30','command':'ping 192.168.30.28 -c 3','expected':'من PC6 إلى PC5: نجاح بعد ARP؛ لا نخفي فقد الحزم الأولية إن حدث.'},
        {'task':'التوجيه بين VLANs داخل المبنى B','command':'ping 192.168.40.30 -c 3','expected':'من PC6 إلى PC7: نجاح عبر بوابة R2؛ لا توجد قواعد forward تمنع الاتصال بين الأقسام.'},
        {'task':'الاتصال بين المبنيين','command':'ping 192.168.20.20 -c 3\nping 192.168.10.20 -c 3','expected':'من PC6 إلى PC4 وPC2: نجاح الطلب والرد عبر R2 وR1. نفّذ مصفوفة الاتصال الكاملة بين الحواسيب أيضًا.'},
        {'task':'اختبار انقطاع الوصلة واستعادتها على الوجهة نفسها','command':'# R1\n/interface ethernet disable ether2\n# PC6, after OSPF withdrawal\nping 192.168.20.20 -c 3\n# R1\n/interface ethernet enable ether2\n# PC6, after OSPF reconvergence\nping 192.168.20.20 -c 3','expected':'أثبت نجاح الوجهة قبل القطع، ثم فشلها وزوال مسار OSPF، ثم نجاحها بعد الاستعادة. يبقى الاتصال المحلي في المبنى B متاحًا. المطالبات والتعليقات تحدد الأجهزة المختلفة.'},
        {'task':'إعادة الفتح واختبار بقاء الإعدادات','command':'# VPCS\nsave\n# RouterOS\n/system resource print\n/routing ospf neighbor print detail without-paging','expected':'بعد إيقاف آمن وإعادة فتح المشروع: تبقى العناوين والإعدادات، تعود الجيرة ويعمل الاتصال البعيد دون إعادة لصق الإعدادات.'},
    ]
    warning='محاكاة IPv4 معزولة، وليست تنفيذًا لعميل أو اعتمادًا إنتاجيًا. CHR يحاكي دور السويتش برمجيًا، وليس عتاد Cisco أو سرعته. VPCS أداة اختبار IP لا نظام موظف كامل. لا اتصال بالإنترنت أو NAT أو DHCP أو VPN. كل VLANs مسموح لها التوجيه؛ لا ادعاء عزل أمني بينها.'
    notes=[
        'هذا مشروع GNS3 كامل بأجهزة وروابط حقيقية داخل المحاكي، وليس ملف Packet Tracer أو مجرد صورة. أُعيد بناؤه من صورة المستخدم وخطة أوامره؛ لم يُحوّل ملف PKT آليًا.',
        'نفس العدد والبنية: R1 وR2 وS1 وS2 وPC1–PC8. السويتشان CHR بدور L2 ويملكان 26 واجهة افتراضية للحفاظ على أرقام منافذ الخطة.',
        'على الراوترين: g0/1 الأصلي يقابله ether1 للـTrunk، وg0/0 يقابله ether2 للربط الموجّه. على السويتشين: fa0/1–24 تقابل ether1–24، وg0/1 يقابله ether25، وg0/2 يقابله ether26.',
        'منافذ 1–5 معرفة لقسم CCNA و23–24 لقسم HR؛ المنافذ غير الموصولة 2–4 و6–22 و26 أُغلقت صراحة. منفذ Trunk يحمل VLANs المحلية فقط؛ لا يوجد عنوان إدارة أو SVI على السويتشين.',
        'أوامر Cisco enable وconf t وencapsulation dot1Q وrouter ospf ليست أوامر RouterOS. استخدم ملفات RSC المرفقة، لا تلصق نص Cisco في أجهزة CHR.',
        'لم تُنسخ كلمات المرور القصيرة أو Telnet. يُضبط حساب admin بكلمة مرور محلية قوية عبر LabPassword، وتُعطل خدمات الإدارة الشبكية؛ الدخول من Console. حماية input على الراوتر لا تمنع حركة forward بين الأقسام.',
        'OSPFv2 في Area 0 على شبكة الربط 192.168.50.0/24، ونوع Ethernet broadcast بتوقيتاته الافتراضية. واجهات VLANs passive: تُعلن شبكاتها ولا ترسل Hello إلى الحواسيب.',
        'الوصلة بين الراوترين موجّهة وليست Trunk، حتى لو حملت هذا الوصف في الصورة. الشبكات والأقنعة هي نفسها في مثال المستخدم.',
        'شبكة /27 توفر 30 عنوانًا صالحًا تشمل البوابة، أي 29 حاسوبًا مع بوابة واحدة. شبكة /26 توفر 62 عنوانًا صالحًا، فتترك 61 حاسوبًا بعد البوابة وتكفي 50 حاسوبًا.',
        'عنوان PC1 مقترح لأن عنوانه غير ظاهر في الصورة. عناوين بقية الجدول تتوافق مع التسميات أو وجهات Ping الظاهرة، وربط المنافذ موثق كخطة إعادة بناء لا كتصدير من PKT.',
        'RouterOS يحفظ التغييرات تلقائيًا؛ VPCS يحتاج save. احتفظ بمجلد المشروع الكامل وأقراصه الخاصة والاعتماد على صورة CHR الأصلية، لا ملف GNS3 وحده.',
        warning,
    ]
    addresses=[{'device':'R1' if v<30 else 'R2','interface':'vlan'+str(v),'address':gw+'/'+subnet.split('/')[1],'vlan':v} for v,subnet,gw,_ in SUBNETS]
    addresses += [{'device':'R'+str(n),'interface':'ether2','address':f'192.168.50.{n}/24','vlan':None} for n in (1,2)]
    addresses += [{'device':pc,'interface':'eth0','address':ip+'/'+str(prefix),'vlan':vlan} for pc,_,_,vlan,ip,prefix,*_ in PCS]
    wiring=['R1 ether2 <-> R2 ether2 | routed / OSPF Area 0 | 192.168.50.0/24','R1 ether1 <-> S1 ether25 | tagged trunk | VLANs 10,20','R2 ether1 <-> S2 ether25 | tagged trunk | VLANs 30,40']+[f'{pc} eth0 <-> {sw} ether{port} | access VLAN {vlan}' for pc,sw,port,vlan,*_ in PCS]
    sources=[
        {'title':'خطة مقابلة تصميم المستخدم مع GNS3','url':'assets/network-'+ID+'/CISCO-MAPPING.md','kind':'توثيق إعادة بناء من متطلبات المستخدم','decision':'استُخدمت لإعادة بناء التصميم والربط والعناوين داخل GNS3؛ ملف PKT والصورة القديمة محفوظان خصوصيًا ولا يُقدمان كدليل تشغيل GNS3.'},
        {'title':'MikroTik — OSPF','url':'https://help.mikrotik.com/docs/spaces/ROS/pages/328206/OSPF','kind':'مرجع رسمي للإحالة','decision':'صياغة RouterOS 7 تستخدم instance وarea وinterface-template؛ يُفصل المصدر التنفيذي عن صياغة IOS. الرابط للإحالة؛ التشغيل المسجل هو دليل دعم الأوامر محليًا.'},
        {'title':'MikroTik — Bridge VLAN Table','url':'https://help.mikrotik.com/docs/spaces/ROS/pages/28606465/Bridge+VLAN+Table','kind':'مرجع رسمي','decision':'ضبط tagged وuntagged وPVID ثم تفعيل VLAN filtering. لا نساوي الفصل المنطقي بمنع الاتصال الموجّه.'},
        {'title':'MikroTik — Cloud Hosted Router','url':'https://help.mikrotik.com/docs/spaces/ROS/pages/18350234/Cloud+Hosted+Router+CHR','kind':'مرجع رسمي','decision':'صورة CHR تُجهّز خارج الموقع؛ لا نوزع صورة المورد. حد الرخصة المجانية لا يسمح باستنتاج أداء شبكة فعلية من Ping.'},
    ]
    guides=[build_guide(d['name'],configs[d['name']],d['kind']) for d in devices]
    p={'id':ID,'number':13,'platform':'gns3','labType':'campus-ospf','enterprise':True,'count':12,'title':'ربط مبنيين — VLANs وOSPF داخل GNS3','en':'Two-building GNS3 VLAN and OSPF lab','businessAr':'إعادة تنفيذ شبكة المستخدم كاملة — MikroTik CHR وVPCS','description':'راوتران وسويتشان وثمانية حواسيب داخل GNS3، بنفس توزيع الصورة: VLANs 10 و20 في المبنى A، و30 و40 في المبنى B، وOSPF بين الراوترين على 192.168.50.0/24.','delta':'تنفيذ فعلي داخل GNS3 بدل الاكتفاء بإرفاق ملف Packet Tracer، مع إعدادات RouterOS 7 المكافئة وخطة ربط واختبارات موثقة.','skills':['GNS3','RouterOS 7','VPCS','802.1Q','VLSM','OSPFv2 Area 0'],'assetPath':'assets/network-'+ID,'downloadPath':'assets/enterprise-networks/'+ID+'.zip','imageName':'shot1.png' if actual else 'shot1.svg','imageWidth':capture.get('width',2000) if actual else 1730,'imageHeight':capture.get('height',1400) if actual else 1330,'equipment':{'phones':0,'printers':0,'cameras':0,'nvr':0},'linuxCount':0,'ramGiB':1.0,'chrCount':4,'layout':'two-building-router-on-a-stick','limits':warning,'commandNotes':notes+REFERENCE_NOTES,'commandReference':REFERENCE,'commandGuides':guides,'sourceSha256':source_sha,'devices':devices,'configs':[{'name':d['name'],'commands':configs[d['name']]} for d in devices],'verification':verification,'addresses':addresses,'wiring':wiring,'tests':tests,'sources':sources,'departments':[{'ar':label,'site':'Building-A' if vlan<30 else 'Building-B','vlan':vlan,'devices':[pc[0] for pc in PCS if pc[3]==vlan]} for vlan,_,_,label in SUBNETS],'workOrders':['توصيل جميع الأجهزة والمنافذ داخل GNS3 حسب الجدول.','تطبيق RouterOS وVPCS ثم فحص VLANs وTrunk وجيرة OSPF.','اختبار مصفوفة الاتصال وانقطاع الوصلة واستعادتها وبقاء الإعدادات بعد إعادة الفتح.'],'incident':'إذا نجح الاتصال داخل VLAN وفشل إلى المبنى الآخر، افحص البوابة والقناع ثم Trunk وجيرة OSPF والمسارات ومسار العودة.','policies':[{'site':'Lab','source':a,'destination':b,'protocol':'IPv4','ports':'any','ingress':'routed','egress':'routed','decision':'ALLOW','reason':'كل VLANs مسموح لها التوجيه بعد تعلم المسارات؛ حماية input تخص الراوتر نفسه فقط.'} for a,b in [('VLAN10','VLAN20'),('VLAN30','VLAN40'),('VLAN10','VLAN30'),('VLAN20','VLAN40'),('VLAN30','VLAN20')]]}
    table='| الحاسوب | السويتش والمنفذ | VLAN | IPv4 | البادئة | البوابة |\n|---|---|---|---|---|---|\n'+'\n'.join(f'| `{pc}` | `{sw} ether{port}` | `{vlan}` | `{ip}` | `/{prefix}` | `{gw}` |' for pc,sw,port,vlan,ip,prefix,gw,*_ in PCS)
    readme='# 13 — '+p['title']+'\n\n'+p['description']+'\n\n## متطلبات التشغيل\n\n- GNS3 GUI وServer بإصدار متوافق مع 2.2.61، وQEMU وVPCS وuBridge.\n- صورة MikroTik CHR 7.20.4 في مجلد QEMU الخاص بالمستخدم؛ شغّل prepare-image.py إن لم تكن موجودة. لا توجد صور موردين داخل ZIP.\n- أربعة أجهزة CHR بذاكرة 256 MiB لكل جهاز، أي 1 GiB إجمالًا إضافة إلى GNS3 والنظام؛ يُنصح بتوفير 4 GiB أو أكثر للمضيف. ليس هذا قياس أداء.\n- لا Cisco ولا Linux ولا Packet Tracer مطلوب لفتح هذه النسخة. لا Cloud أو NAT node يربط المختبر بشبكة جهازك.\n\n## الفتح والتطبيق\n\n- استخرج الحزمة، ثم شغّل `python3 prepare-project.py --destination ~/GNS3/projects/enterprise-labs-v3/e13-campus-ospf` لإنشاء نسخة خاصة جديدة؛ يرفض المساعد استبدال مجلد موجود.\n- افتح `e13-campus-ospf.gns3` من النسخة الخاصة في GNS3. الأجهزة لا تبدأ تلقائيًا، والإعدادات العامة لا تُطبق تلقائيًا عند فتح الملف.\n- شغّل أجهزة CHR الأربعة أولًا. على الصورة النظيفة ادخل بحساب admin، ثم اختر كلمة مرور محلية قوية عند الطلب وارفض عرض الترخيص التجريبي إن لم تكن تحتاجه.\n- في Console لكل CHR عرّف متغير LabPassword بكلمة مرورك المحلية ذات 16 حرفًا أو أكثر، ثم طبّق ملفه RSC مرة واحدة فقط.\n- لا تلصق الملفات مرة ثانية فوق الأجهزة المعدة؛ لا يعيد المشغّل تطبيقها. ملفات VPCS تضبط العناوين الثابتة، ولا توجد خدمة DHCP.\n- شغّل الحواسيب الثمانية، وراجع show ip ثم save. ملفات VPCS مضمنة أيضًا في startup_script؛ إن لم تُحمّل طبّق ملف كل حاسوب يدويًا.\n- انتظر تقارب OSPF، ثم نفّذ الاختبارات وسجّل النتائج الفعلية؛ RouterOS يحفظ التغييرات تلقائيًا.\n- أغلق CHR بأمر system shutdown وتأكيده، ثم أوقف المحاكيات بعد اكتمال الإغلاق. انسخ مجلد العمل الكامل مع اعتماده على صورة CHR؛ ملف GNS3 وحده ليس نسخة احتياطية للأقراص.\n\n```routeros\n:global LabPassword "YOUR_OWN_16_PLUS_CHARACTER_PASSWORD"\n```\n\n## الحواسيب\n\n'+table+'\n\n## خطة الربط\n\n```text\n'+'\n'.join(wiring)+'\n```\n\n## ملاحظات وقرارات التنفيذ\n\n'+'\n'.join('- '+n for n in notes)+'\n\n## حالة الأدلة\n\n'+('نجحت الاختبارات الأساسية المسجلة ذات بصمة المصدر المطابقة. راجع verification.json للعدد والنطاق؛ لا يعني ذلك قبولًا إنتاجيًا أو تدقيقًا أمنيًا.' if verification.get('basicChecksPassed') else 'المصدر جاهز، لكن لا يوجد نجاح تشغيل مسجل مطابق لهذه البصمة بعد. راجع verification.json ولا تنقل نتائج أي شبكة سابقة.')+'\n'
    runbook='# التشخيص والتسليم\n\n- افحص كابل الحاسوب والمنفذ، ثم show ip والعنوان والقناع والبوابة.\n- على S1 وS2 افحص PVID وجدول Bridge VLAN؛ يجب أن تكون وصلة ether25 موسومة، ومنافذ الحواسيب غير موسومة.\n- لا يوجد عنوان IP للسويتش أو SVI، والإدارة من Console؛ فشل Ping إلى سويتش بلا عنوان ليس عطل توجيه.\n- افحص ether2 بين الراوترين وعنواني شبكة 50 ثم جيرة OSPF وحالة Full والمسارات الديناميكية.\n- مهلة الجار الافتراضية قد تبلغ 40 ثانية؛ انتظر زوال المسار فعلًا في اختبار الانقطاع، ولا تفترض الفشل فور تعطيل أحد الطرفين.\n- لا توجد قواعد forward تمنع الأقسام؛ فشل Ping لا يثبت نجاح عزل أمني.\n- اختبر الوجهة نفسها من المصدر نفسه قبل القطع وبعده وبعد الاستعادة؛ اختبر اتصالًا محليًا في المبنى B أثناء العطل.\n- بعد نجاح التهيئة، احفظ VPCS وأوقف الأجهزة بأمان وأعد فتحها دون إعادة لصق الملفات. احتفظ بالأقراص الخاصة وسجل النتائج ولا تنشر كلمات المرور أو التصدير الخاص.\n\n## اختبارات القبول المتوقعة\n\n'+'\n\n'.join('### '+t['task']+'\n```text\n'+t['command']+'\n```\n'+t['expected'] for t in tests)+'\n'
    packet='# مسار الحزمة من PC6 إلى PC4\n\n- يرى PC6 أن 192.168.20.20 خارج شبكته 192.168.30.0/27، فيتعلم MAC بوابته 192.168.30.1 باستخدام ARP.\n- يرسل إطارًا غير موسوم إلى S2 ether1 ضمن VLAN 30؛ يحوله S2 إلى إطار موسوم 802.1Q على ether25.\n- يستقبله R2 على ether1 ثم vlan30، ويختار مسار OSPF إلى 192.168.20.0/24 عبر 192.168.50.1 على ether2.\n- يستقبل R1 الحزمة من ether2 ثم يوجهها إلى vlan20 على ether1؛ يرسل S1 من ether24 غير الموسوم إلى PC4.\n- يعود الرد بالعكس عبر بوابتي المبنيين؛ لا NAT أو VPN. OSPF يعلن المسارات ولا ينقل البيانات داخل نفق.\n- حماية input على الراوتر تخص الحزم الموجهة إليه؛ بيانات المستخدمين العابرة تستخدم forward المسموح في هذا المختبر.\n'
    source_doc='# مصادر إعادة بناء الشبكة وحدود الأدلة\n\n'+'\n\n'.join('## '+s['title']+'\n\n'+s['kind']+'\n\n'+s['decision']+'\n\n'+(s['url'] if s['url'].startswith('https://') else '`CISCO-MAPPING.md`') for s in sources)+'\n\n- الصورة الأصلية وملف Packet Tracer محفوظان خصوصيًا للمقارنة فقط؛ الصورة المنشورة الحالية يجب أن تكون من GNS3 أو مخططًا موسومًا بوضوح حتى تتوفر لقطة فعلية.\n- أدلة هذه النسخة مرتبطة ببصمة المصدر الحالي فقط؛ لا تُنقل فحوص مشاريع 1–12 أو أي لقطة Packet Tracer إلى هذا المشروع.\n- full passed يبقى false: لا اعتماد إنتاجي أو قياس throughput أو اختبار كل تهديد أمني أو سلوك عتاد Cisco.\n'
    mapping='# المقابلة بين تصميم المستخدم وتنفيذ GNS3\n\n- المشروع أُعيد بناؤه من الصورة والأوامر، لا بتحويل ملف PKT أو تغيير امتداده. تتطابق البنية والعناوين وVLANs وOSPF، وتختلف المنصة وصياغة الأوامر.\n- الراوتران R1 وR2 هما CHR/RouterOS 7. السويتشان S1 وS2 هما CHR يعملان كجسري L2 مع VLAN filtering، لا Ethernet switch عام بلا إعدادات.\n- الحواسيب PC1–PC8 هي VPCS بعناوين ثابتة؛ لا حواسيب معاد تسميتها كهواتف أو معدات غير موجودة في الصورة.\n- g0/1 على الراوتر يقابل ether1، وg0/0 يقابل ether2. fa0/1–24 على السويتش تقابل ether1–24، وg0/1 يقابل ether25، وg0/2 يقابل ether26.\n- encapsulation dot1Q تقابل واجهات VLAN على ether1، وAccess VLAN تقابل PVID وجدول Bridge VLAN، وTrunk يقابله tagged ether25 على السويتش.\n- router ospf يقابله OSPF instance وarea وinterface-template. تُستخدم passive على واجهات الأقسام مع إبقاء إعلان شبكاتها.\n- لا enable أو line console أو line vty في RouterOS. لا ننسخ كلمات المرور القصيرة أو Telnet؛ الحماية عبر حساب admin محلي قوي، وتعطيل خدمات الإدارة الشبكية وConsole داخل المختبر.\n- رسالة التحذير تقابل system note، وحفظ RouterOS تلقائي؛ VPCS يحتاج save. ليس مطلوبًا جهاز Cisco أو IOS أو Packet Tracer لهذه الحزمة.\n'
    docs={'implementation':readme,'sources':source_doc,'operations':runbook,'packet':packet}
    p['documents']={key:blocks(value) for key,value in docs.items()}
    save(ID+'.gns3',topology)
    for d in devices:save(d['file'],configs[d['name']])
    for filename,content in [('README.md',readme),('RUNBOOK.md',runbook),('SOURCES.md',source_doc),('PACKET-WALK.md',packet),('CISCO-MAPPING.md',mapping),('commands-guide.txt',render_text(p['title'],guides)),('commands.txt','\n\n'.join('===== '+n+' =====\n'+c for n,c in configs.items())),('wiring.txt','\n'.join(wiring)+'\n')]:save(filename,content)
    save('project-spec.json',{'id':ID,'platform':'gns3','labType':'campus-ospf','count':12,'linux':[],'sourceSha256':source_sha,'subnets':[{'vlan':v,'network':s,'gateway':g} for v,s,g,_ in SUBNETS]})
    save('verification.json',verification);save('acceptance-tests.json',tests);save('project.json',p)
    with (FOLDER/'addresses.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['device','interface','address','vlan']);w.writeheader();w.writerows(addresses)
    with (FOLDER/'pc-addresses.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['device','switch','port','vlan','ip','prefix','gateway']);w.writerows(pc[:7] for pc in PCS)
    with (FOLDER/'results-template.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['test','actual_result','status','evidence','notes']);w.writerows((i,'','','','') for i in range(1,len(tests)+1))
    shutil.copyfile(SITE/'tools/prepare-campus-project.py',FOLDER/'prepare-project.py')
    shutil.copyfile(SITE/'assets/network-04-department-vlans/prepare-image.py',FOLDER/'prepare-image.py')
    if actual:
        if (FOLDER/'shot1.svg').exists():(FOLDER/'shot1.svg').unlink()
    else:
        # Explicit design fallback, never passed off as an application screenshot.
        svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="-840 -530 1730 1330"><rect x="-840" y="-530" width="1730" height="1330" fill="#f8fafc"/>'
        for d in drawings:svg+=f'<g transform="translate({d["x"]} {d["y"]})">'+d['svg'].split('>',1)[1].rsplit('</svg>',1)[0]+'</g>'
        names={n['node_id']:n for n in nodes}
        for link in links:
            a,b=[names[e['node_id']] for e in link['nodes']];svg+=f'<path d="M{a["x"]} {a["y"]} L{b["x"]} {b["y"]}" stroke="#475569" stroke-width="3"/>'
        for n in nodes:svg+=f'<rect x="{n["x"]-30}" y="{n["y"]-20}" width="90" height="45" rx="7" fill="#fff" stroke="#334155"/><text x="{n["x"]+15}" y="{n["y"]+8}" font-family="sans-serif" font-size="22" text-anchor="middle">{n["name"]}</text>'
        svg+='<text x="20" y="720" text-anchor="middle" font-family="sans-serif" font-size="20" fill="#b45309">DESIGN ONLY / NOT A GNS3 CAPTURE</text></svg>\n';save('shot1.svg',svg)
    with zipfile.ZipFile(SITE/p['downloadPath'],'w',zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(FOLDER.rglob('*')):
            if path.is_file():archive.write(path,ID+'/'+str(path.relative_to(FOLDER)))
    return p
