"""Human-readable RouterOS/VPCS reference; never changes the runnable configs."""

REFERENCE_NOTES = [
    'هذا دليل قراءة وشرح، وليس سكربتًا للصق. انسخ إعدادات الجهاز من ملفه .rsc أو .vpc فقط.',
    'في RouterOS تكون المطالبة مثل [admin@HQ-SW1] >. لا توجد أوضاع enable أو configure terminal؛ المسارات الكاملة تبدأ بـ /.',
    'F1 للمساعدة وTab للإكمال. أسطر الأمثلة العامة مرجع اختياري، وليست إعدادات إضافية واجبة للمشروع.',
    'RouterOS يحفظ تغييرات الإعدادات تلقائيًا. /export تصدير نصي وليس بديلًا عن حفظ مجلد GNS3 والأقراص.',
    'إعادة التشغيل تقطع الاتصال. لا تنفذها أثناء التطبيق أو قبل حفظ نسخة عمل خارج الجهاز.',
    'اختر كلمة مرور محلية قوية. تصنيفات Type 7 وType 5 ليست إعدادات RouterOS؛ لا نستخدم كلمات المرور القصيرة الواردة في المثال.',
    'على سويتش Bridge توضع إدارة IP على الـ Bridge أو واجهة VLAN المناسبة، لا على منفذ عضو في الـ Bridge. المنفذ الموجّه في RouterOS يمكن أن يحمل IP.',
    'الرموز YOUR_* و<...> قيم تستبدلها بنفسك، وليست أوامر صالحة للتطبيق كما هي.',
]

REFERENCE = [
    {'title':'Basic & Show Commands — الأساسيات والفحص','description':'أوامر قراءة لا تغيّر إعدادات المختبر.','commands':[
        {'command':'/system identity print','explanation':'عرض اسم الجهاز والتأكد أنك في الجهاز المطلوب.'},
        {'command':'/system resource print','explanation':'عرض إصدار RouterOS والذاكرة والمعالج.'},
        {'command':'/interface print without-paging','explanation':'عرض الواجهات وحالة التشغيل دون توقف الصفحات.'},
    ]},
    {'title':'Clock & Time — الساعة والمنطقة الزمنية','description':'الساعة لا تثبت تاريخ إنجاز المشروع؛ لا نضع تاريخًا مصطنعًا.','commands':[
        {'command':'/system clock print','explanation':'عرض الوقت والمنطقة الزمنية الحالية.'},
        {'command':'/system clock set time-zone-name=Asia/Riyadh','explanation':'مثال اختياري لتغيير المنطقة الزمنية إلى الرياض، وليس ضبط التاريخ نفسه.'},
    ]},
    {'title':'Save, Export & Reboot — الحفظ والتصدير وإعادة التشغيل','description':'مرجع اختياري؛ أوامر التصدير والنسخ قد تُنشئ ملفات، وإعادة التشغيل تسبب انقطاعًا.','commands':[
        {'command':'/export','explanation':'عرض تصدير نصي للإعدادات؛ احفظه محليًا ولا تنشر الأسرار.'},
        {'command':'/export file=network-config','explanation':'إنشاء network-config.rsc داخل الجهاز. انسخه خارج الجهاز؛ الأسرار لا تُصدّر افتراضيًا.'},
        {'command':'/system reboot','explanation':'أمر اختياري يطلب تأكيد إعادة التشغيل؛ لا يُنفّذ ضمن إعدادات المشروع.'},
    ]},
]


def classify(command):
    """Group every actual executable line; no guessed interfaces or hidden commands."""
    c=command.strip()
    if c.startswith((':global PeerPublicKey', ':if ([:len $PeerPublicKey]', ':global PeerKey', ':if ([:len $PeerKey', '/interface wireguard')):
        return 'WireGuard VPN — النفق والمفاتيح', 'أنشئ النفق أولًا ثم تبادل المفاتيح العامة فقط؛ لا تنقل المفتاح الخاص.'
    if c.startswith((':global', ':if', '/user', '/ip service', '/ip dhcp-client', '/tool mac-server', '/tool romon', '/tool bandwidth-server', '/ip neighbor', '/ipv6 settings')):
        return 'Security & Console — الحماية والدخول', 'تهيئة كلمة المرور وتقليل خدمات الإدارة؛ يبقى Serial Console في GNS3 وسيلة التهيئة.'
    if c.startswith('/system identity'):
        return 'Device Identity — اسم الجهاز', 'تحديد هوية الجهاز قبل تهيئة منافذه.'
    if c.startswith('/interface bridge'):
        return 'Switch, Bridge & Ports — السويتش والمنافذ', 'ربط منافذ السويتش وتطبيق Access/Trunk وVLAN Filtering عندما توجد في هذا المشروع.'
    if c.startswith('/interface vlan'):
        return 'VLAN Interfaces — واجهات الأقسام', 'إنشاء واجهات VLAN على المنفذ أو الـ Bridge المحدد فعليًا في المختبر.'
    if c.startswith('/interface list'):
        return 'Interface Lists — مجموعات الواجهات', 'تجميع الواجهات لتطبيق قواعد LAN وWAN وSITE بوضوح.'
    if c.startswith('/ip address'):
        return 'IP Addressing — العناوين', 'ضبط العنوان والقناع على الواجهة المناسبة أو فحصهما.'
    if c.startswith(('/ip pool', '/ip dhcp-server')):
        return 'DHCP — توزيع العناوين', 'تحديد مجال التوزيع والبوابة وخادم DHCP للأقسام الموجودة.'
    if c.startswith('/ip hotspot'):
        return 'Guest Portal — بوابة الضيوف الاختيارية', 'HotSpot مرحلة مستقلة بعد التحقق من العزل؛ لا تعني تغطية Wi-Fi أو شهادة TLS موثوقة.'
    if c.startswith('/system logging'):
        return 'Central Syslog — تجميع السجلات', 'إرسال أحداث الجهاز إلى مستقبل Linux؛ UDP غير مشفر ولا يثبت وصول تنبيه للمشغّل.'
    if c.startswith('/ip settings'):
        return 'Layer 2 Scope — نطاق السويتش', 'تعطيل توجيه IPv4 على سويتش التحويل؛ التوجيه والسياسة على Firewall.'
    if c.startswith('/ip dns'):
        return 'DNS — الأسماء', 'إعداد سجل الاختبار الداخلي؛ لا يعني وجود إنترنت حقيقي.'
    if c.startswith('/routing ospf'):
        return 'OSPFv2 — التوجيه الديناميكي', 'عملية OSPF والمنطقة وقوالب الواجهات؛ الجيرة على وصلة الراوترين فقط، وشبكات الأقسام تُعلن بواجهات سلبية.'
    if c.startswith('/ip route'):
        return 'Routing — التوجيه', 'ضبط البوابة ومسارات الشبكات؛ تحقق من مسار العودة أيضًا.'
    if c.startswith('/ip firewall nat'):
        return 'NAT — ترجمة العناوين', 'ترجمة الخروج نحو مزود المختبر الوهمي فقط، لا نحو شبكة جهازك.'
    if c.startswith('/ip firewall'):
        return 'Firewall & Access — الجدار الناري والصلاحيات', 'ترتيب قواعد السماح والمنع مهم. بعض اختبارات Ping يجب أن تفشل لإثبات العزل.'
    if c.startswith(('/tool netwatch', '/log')):
        return 'Monitoring — المتابعة والسجل', 'متابعة عطل النفق وتسجيل حالته دون الادعاء بوجود منصة مراقبة خارجية.'
    if c.startswith('/export'):
        return 'Save & Export — حفظ نسخة إعدادات', 'التصدير النصي لا يحفظ الأقراص أو مفاتيح VPN الخاصة افتراضيًا.'
    if c.startswith(('set pcname', 'ip ', 'save', 'show ', 'ping ', 'trace ')):
        return 'VPCS — جهاز المستخدم واختبار الاتصال', 'VPCS جهاز اختبار IPv4، وليس نظام تشغيل موظف أو خادم أعمال كاملًا.'
    return 'Other Commands — أوامر أخرى', 'سطر من إعدادات هذا الجهاز؛ اقرأ الدليل قبل التطبيق.'


def explain(command):
    if command.startswith('/routing ospf instance add'):
        return 'إنشاء عملية OSPFv2 وتحديد Router ID فريد؛ الاسم محلي وليس رقم عملية Cisco.'
    if command.startswith('/routing ospf area add'):
        return 'إنشاء المنطقة الأساسية Area 0 وربطها بعملية OSPF المحددة.'
    if command.startswith('/routing ospf interface-template add'):
        return ('إعلان شبكة VLAN في Area 0 دون إرسال Hello أو تكوين جيرة مع الحواسيب؛ passive لا يمنع توجيه بيانات المستخدمين.' if command.endswith(' passive') else 'إشراك وصلة الراوترين في OSPF Area 0 بنوع Ethernet broadcast وتوقيتاته الافتراضية؛ يجب تطابق المنطقة والشبكة على الطرفين.')
    if command.startswith('/routing ospf neighbor print'):
        return 'عرض الجيران وحالة التقارب؛ Full يثبت قيام الجيرة، لكنه وحده لا يثبت اتصال الحواسيب.'
    if command.startswith('/system note set'):
        return 'إظهار رسالة تحذير عند الدخول؛ ليست آلية للتحكم بالصلاحيات.'
    if command.startswith(':global LabPassword'):
        return 'استخدام متغير كلمة المرور الذي عرّفته بنفسك؛ لا توجد كلمة مرور مشتركة منشورة.'
    if command.startswith(':global PeerPublicKey'):
        return 'استخدام المفتاح العام للراوتر الآخر، وليس مفتاح هذا الراوتر الخاص.'
    if command.startswith(':if'):
        return 'التحقق من المتغير المطلوب وإيقاف التطبيق عند عدم توفيره؛ لا تتجاوز رسالة الخطأ.'
    if command.startswith('set pcname'):
        return 'تسمية جهاز الاختبار بما يطابق مخطط GNS3.'
    if command == 'ip dhcp':
        return 'طلب عنوان تلقائي؛ نفّذه بعد جاهزية الراوتر وخادم DHCP.'
    if command.startswith('ip '):
        return 'ضبط عنوان VPCS وقناعه يدويًا وفق خطة هذا المشروع.'
    if command == 'save':
        return 'حفظ إعدادات VPCS في ملف بدء التشغيل الخاص به.'
    if command.startswith('/export'):
        return 'تصدير الإعدادات نصيًا؛ احتفظ بنسخة خارج الجهاز واختبر الاستعادة منفصلة.'
    if ' print' in command:
        return 'عرض الحالة الحالية للتحقق دون تغيير الإعدادات؛ without-paging يمنع انتظار صفحات إضافية.'
    if command.startswith('/ip firewall nat add'):
        if 'action=dst-nat' in command:
            return 'نشر منفذ الخدمة المحدد فقط بتحويل الوجهة إلى خادم DMZ؛ قاعدة forward تحدد السماح بعد التحويل.'
        if 'action=accept' in command:
            return 'استثناء المرور المحدد من NAT كي يبقى عنوان الإدارة ظاهرًا على الراوتر الحدودِي؛ يلزم مسار عودة.'
        if 'action=src-nat' in command:
            return 'تغيير المصدر إلى العنوان المحدد ضمن نطاق WireGuard المسموح، لإيصال سجل الراوتر الحدودِي إلى المقر.'
        return 'ترجمة مصدر الخروج باستخدام masquerade على WAN التجريبي، لا على نفق الشركة.'
    descriptions = [
        ('/system identity set', 'تعيين اسم الجهاز الذي يظهر في مطالبة الطرفية وفي توثيق المختبر.'),
        ('/user set', 'تعيين كلمة مرور admin من المتغير المحلي LabPassword، لا من قيمة منشورة.'),
        ('/ip service disable', 'تعطيل خدمات الإدارة الشبكية القابلة للتعديل؛ dynamic=no يستثني خدمات النظام الديناميكية.'),
        ('/ip dhcp-client remove', 'إزالة DHCP Client الافتراضي من CHR النظيف لمنع طلب عنوان غير مخطط على منفذ الربط.'),
        ('/tool bandwidth-server set', 'إيقاف خادم اختبار السرعة؛ هذا لا يضبط سرعة المنفذ ولا يضيف سياسة QoS.'),
        ('/tool romon set', 'إيقاف إدارة RoMON في هذا المختبر.'),
        ('/tool mac-server', 'منع الإدارة المعتمدة على MAC من منافذ الشبكة؛ التهيئة هنا عبر Console.'),
        ('/ip neighbor discovery-settings', 'منع نشر معلومات اكتشاف الجهاز عبر واجهات الشبكة.'),
        ('/ipv6 settings', 'طلب تعطيل IPv6 لأن خطة المختبر وسياسات الجدار الناري هنا خاصة بـ IPv4؛ راجع الحالة ومتطلبات RouterOS.'),
        ('/interface bridge port add', 'ضم المنفذ إلى السويتش البرمجي؛ pvid يحدد VLAN لمنفذ Access، وframe-types يحدد الإطارات المقبولة.'),
        ('/interface bridge vlan add', 'تحديد منافذ Tagged وUntagged لكل VLAN على هذا السويتش وفق التوصيلات.'),
        ('/interface bridge set', 'تفعيل ترشيح VLAN بعد إنشاء جدول العضوية، لتجنب قطع الإدارة أثناء التهيئة.'),
        ('/interface bridge add', 'إنشاء Bridge للسويتش البرمجي؛ RSTP يحمي من حلقات الطبقة الثانية ضمن إمكانات المختبر.'),
        ('/interface vlan add', 'إنشاء واجهة منطقية للـ VLAN على المنفذ أو Bridge المذكور، كي تحمل عنوان البوابة أو الإدارة.'),
        ('/interface list member add', 'إلحاق الواجهة بمجموعة LAN أو WAN أو SITE التي تستخدمها قواعد الجدار الناري.'),
        ('/interface list add', 'إنشاء مجموعة واجهات باسم واضح قبل إسناد منافذها واستخدامها في السياسات.'),
        ('/ip address add', 'إسناد عنوان IP وقناعه للواجهة المذكورة؛ يجب ألا يتكرر العنوان على جهاز آخر.'),
        ('/ip pool add', 'إنشاء مجال العناوين الذي يوزعه DHCP، منفصلًا عن العناوين الثابتة للبوابة والسويتشات.'),
        ('/ip dhcp-server network add', 'إرسال القناع والبوابة وDNS لعملاء هذا المجال عبر DHCP.'),
        ('/ip dhcp-server add', 'تشغيل DHCP على واجهة القسم وربطه بمجال العناوين ومدة التأجير.'),
        ('/ip dns static add', 'إضافة اسم الاختبار الداخلي وعنوانه الثابت؛ لا يعتمد على DNS عام.'),
        ('/ip dns set', 'السماح بطلبات DNS على الراوتر؛ في مراحل الحماية تقيد قواعد input من يستطيع الوصول إليه.'),
        ('/ip route add', 'إضافة مسار الوجهة عبر البوابة أو النفق المحدد؛ وجود مسار العودة شرط لنجاح الاتصال.'),
        ('/ip firewall nat add', 'ترجمة عنوان المصدر عند الخروج من WAN التجريبي باستخدام masquerade.'),
        ('/ip firewall address-list add', 'إضافة شبكة إلى قائمة عناوين تستخدمها السياسة، مثل تجميع الشبكات الخاصة لمنع وصول الضيوف إليها.'),
        ('/interface wireguard peers add', 'ربط النفق بالمفتاح العام للطرف الآخر وتحديد عنوانه الخارجي والشبكات المسموح تمريرها.'),
        ('/interface wireguard add', 'إنشاء واجهة WireGuard ومفتاحها المحلي؛ لا تنشر المفتاح الخاص الذي ينشئه الجهاز.'),
        ('/tool netwatch add', 'إعداد متابعة عنوان الطرف الآخر وتشغيل تسجيل up/down عند تغيّر حالته؛ ليس نظام تنبيهات خارجيًا.'),
    ]
    for prefix, description in descriptions:
        if command.startswith(prefix):return description
    if command.startswith('/ip firewall filter add'):
        target='الوصول إلى الراوتر نفسه' if 'chain=input' in command else 'المرور الموجّه بين الشبكات'
        action='السماح' if 'action=accept' in command else 'المنع'
        return f'{action} للحزم المطابقة لشروط السطر في {target}. تُفحص القواعد بالترتيب؛ established,related يسمح بردود الاتصالات المقبولة.'
    if ' add ' in command:
        return 'إضافة العنصر بالقيم الموضحة؛ ينفّذ مرة واحدة على CHR نظيف، لا تعِد لصقه دون مراجعة.'
    if ' remove ' in command:
        return 'إزالة العناصر التي يحددها find في هذا المختبر النظيف؛ راجع النطاق قبل التنفيذ.'
    if ' disable ' in command:
        return 'تعطيل العناصر المحددة، وليس إعادة تشغيل الجهاز أو حذف المشروع.'
    if ' set ' in command:
        return 'تعديل الخاصية الموضحة في السطر؛ تحقق من اسم الجهاز والواجهة قبل التنفيذ.'
    return 'تنفيذ السطر كما ورد في ملف الجهاز فقط بعد استيفاء المتغيرات والمتطلبات.'


def build_guide(name, body, kind):
    sections=[]
    # Preserve executable line order, including repeated/interleaved categories.
    for line in body.splitlines():
        line=line.strip()
        if not line or line.startswith('#'):continue
        title,description=classify(line)
        if not sections or sections[-1]['title']!=title:
            sections.append({'title':title,'description':description,'commands':[]})
        sections[-1]['commands'].append({'command':line,'explanation':explain(line)})
    target=name.removesuffix('-vpn-peers')
    return {'name':name,'target':target,'kind':kind,'prompt':f'{target}>' if kind=='pc' else f'[admin@{target}] >','sections':sections}


def render_text(title, guides):
    platforms='MikroTik RouterOS 7 / Linux / VPCS' if any(g['kind']=='linux' for g in guides) else 'MikroTik RouterOS 7 / VPCS'
    lines=[f'{platforms} — {title}', 'Switch & Router Commands — دليل الأوامر المشروح', '', '========================', 'Notes — ملاحظات قبل التطبيق', '========================', *REFERENCE_NOTES]
    for section in REFERENCE:
        lines+=['', '='*40, section['title'], '='*40, section['description']]
        for item in section['commands']:
            lines += [f'الوظيفة: {item["explanation"]}', f'[admin@DEVICE] > {item["command"]}']
    for guide in guides:
        lines+=['', '='*64, f'Device — {guide["name"]}', '='*64]
        for section in guide['sections']:
            lines+=['', '='*40, section['title'], '='*40, section['description']]
            for item in section['commands']:
                lines += [f'الوظيفة: {item["explanation"]}', f'{guide["prompt"]} {item["command"]}', '']
    return '\n'.join(lines).rstrip()+'\n'
