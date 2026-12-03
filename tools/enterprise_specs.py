"""Research-backed scenarios, not claims of contracts or completed deployments."""
SOURCES = {
    'firewall': ('NIST SP 800-41 Rev.1 — firewall policy', 'https://csrc.nist.gov/pubs/sp/800/41/r1/final', 'رسمي', 'سياسة مكتوبة، فصل مناطق الثقة، واختبار القواعد؛ مرجع مبادئ قديم لا وصفة منتجات حديثة.'),
    'vlan': ('MikroTik — Bridge VLAN Table', 'https://help.mikrotik.com/docs/spaces/ROS/pages/28606465/Bridge+VLAN+Table', 'توثيق الشركة المصنّعة', 'Tagged/Untagged وPVID وCPU port وIngress filtering، لا مجرد إنشاء VLAN IDs.'),
    'floors': ('MikroTik forum — Help on designing Mikrotik network', 'https://forum.mikrotik.com/t/help-on-designing-mikrotik-network/153462', 'تجربة مجتمع', 'مبنى ثلاثة طوابق ومكاتب مستأجرة؛ ضرورة منع الوصول المتبادل مع امتداد VLAN عبر السويتشات.'),
    'business': ('MikroTik forum — Implementing a VLAN solution', 'https://forum.mikrotik.com/t/implementing-a-vlan-solution/267203', 'تجربة مجتمع', 'كاتب النقاش يصف مكتبًا وموقع إنتاج ووصلة ألياف؛ أهم اقتراح: حصر الأجهزة وبناء مصفوفة اتصال قبل تكثير VLANs.'),
    'switches': ('MikroTik forum — CRS or CSS for small business?', 'https://forum.mikrotik.com/t/is-crs-or-css-the-better-choice-for-small-business-networks/272098', 'آراء مجتمع متعارضة', 'اختيار السويتش بحسب المنافذ وPoE والإدارة، وليس بحسب عدد المستخدمين وحده. لا نعتمد التخمينات عن تاريخ تصنيع الأجهزة.'),
    'guest': ('OPNsense — Guest network', 'https://docs.opnsense.org/manual/how-tos/guestnet.html', 'توثيق مصنّع', 'فصل الضيوف عن الإدارة والموارد الداخلية؛ مرجع تصميم وليس صيغة أوامر RouterOS.'),
    'vpn': ('MikroTik — WireGuard', 'https://help.mikrotik.com/docs/spaces/ROS/pages/69664792/WireGuard', 'توثيق الشركة المصنّعة', 'المفتاح العام وAllowed addresses ومسارات العودة وقواعد input/forward؛ لا تنشر المفتاح الخاص.'),
    'files': ('Ubuntu Server — Samba file server', 'https://documentation.ubuntu.com/server/how-to/samba/file-server/', 'توثيق التوزيعة', 'مشاركة ملفات فعلية؛ مثال المصدر يسمح بالضيف، لكن مشروعنا يستخدم مستخدمًا ومصادقة ولا ينسخ guest ok=yes.'),
    'health': ('NIST SP 800-66 Rev.2 — health information security', 'https://csrc.nist.gov/pubs/sp/800/66/r2/final', 'رسمي', 'حماية البيانات الصحية وإدارة المخاطر. الاسترشاد لا يعني امتثال HIPAA أو اعتماد منشأة صحية.'),
    'hotspot': ('MikroTik — HotSpot captive portal', 'https://help.mikrotik.com/docs/spaces/ROS/pages/56459266/HotSpot+-+Captive+portal', 'توثيق الشركة المصنّعة', 'HotSpot ميزة مستقلة عن VLAN وعن تغطية Wi-Fi. تفعيلها اختياري بعد اختبار العزل، وليس شهادة جاهزية بوابة فندق.'),
    'pbx': ('Asterisk — res_pjsip configuration examples', 'https://docs.asterisk.org/Configuration/Channel-Drivers/SIP/Configuring-res_pjsip/res_pjsip-Configuration-Examples/', 'توثيق المشروع', 'Endpoints وAuth وAOR وIdentify؛ لا نفترض أن Ping يثبت مكالمة أو صوتًا ثنائي الاتجاه.'),
    'voip-nat': ('Netgate — NAT for VoIP phones', 'https://docs.netgate.com/pfsense/en/latest/recipes/nat-voip-phones.html', 'توثيق مصنّع', 'أعراض الصوت أحادي الاتجاه وUDP/NAT تعتمد على المزود؛ لا ننسخ استثناء static-port لكل SIP دون تشخيص.'),
    'monitor': ('Prometheus — Node Exporter', 'https://prometheus.io/docs/guides/node-exporter/', 'توثيق المشروع', 'جمع مؤشرات Linux واختبار up؛ لا نسمّي مجرد Netwatch منصة مراقبة مركزية.'),
    'ot': ('NIST SP 800-82 Rev.3 — OT security', 'https://csrc.nist.gov/pubs/sp/800/82/r3/final', 'رسمي', 'فصل IT/OT وتقييد الصيانة ومراعاة السلامة والتوافر. الخادم التجريبي لا يحاكي عملية صناعية أو PLC حقيقيًا.'),
    'modbus': ('Network Engineering — industrial addressing discussion', 'https://networkengineering.stackexchange.com/questions/63517', 'إجابات مجتمع', 'عزل وحدات Modbus خلف بوابة وتجميع القراءة؛ تجنّب العناوين المكررة. ليس تدقيقًا لشبكة مصنع.'),
    'splitdns': ('Netgate — NAT reflection / Split DNS', 'https://docs.netgate.com/pfsense/en/latest/nat/reflection.html', 'توثيق مصنّع', 'Split DNS يقلل الحاجة إلى Hairpin NAT عند الوصول الداخلي إلى خدمة منشورة.'),
    'ha': ('Netgate — High availability recipe', 'https://docs.netgate.com/pfsense/en/latest/recipes/high-availability.html', 'توثيق مصنّع', 'الـHA يحتاج مزامنة حالة واختبار تحويل وفهم مسار الطبقة الثانية؛ راوتران بجوار بعضهما لا يكفيان. هذه الحزم لا تدّعي تنفيذ HA.'),
    'wan': ('MikroTik — WAN backup / recursive routing', 'https://help.mikrotik.com/docs/spaces/ROS/pages/26476608/Failover+WAN+Backup', 'توثيق الشركة المصنّعة', 'فحص Gateway وحده لا يثبت وصول الإنترنت. ازدواج WAN مرحلة توسعة موثقة، غير منفذة في النسخة الأساسية.'),
}
# Counts include providers, network appliances, Linux guests and VPCS fixtures.
SPECS = [
    dict(slug='office', title='شركة خدمات: شبكة مكتب قابلة للتسليم', en='Professional services office', count=10, sites=1, vlans=[10,20,30,99], roles=['INFRA'], features=['files'], sources=['firewall','vlan','switches','files'],
         need='مكتب ناشئ يحتاج ملفات مشتركة، توزيع عناوين، إنترنت تجريبي، وشبكة ضيوف دون كشف إدارة الأجهزة.',
         delta='بنية كاملة من البداية: راوتر حدودي مستقل، Firewall، Core، Access وخادم DNS/NTP/SMB، لا سويتش وحاسوبان فقط.',
         incident='موظف يحصل على عنوان صحيح لكنه لا يفتح الملفات: افصل بين DNS وTCP/445 والمصادقة وصلاحيات المجلد.',
         limits='لا Active Directory؛ حساب Samba محلي. VPCS يمثّل اتصال موظف، لا نظام Windows مكتبيًا.'),
    dict(slug='multi-floor', title='مبنى مكاتب: طوابق وأقسام منفصلة', en='Multi-floor office building', count=18, sites=1, vlans=[10,20,30,99], roles=['INFRA','APP','OPS'], features=['files'], sources=['floors','business','vlan','files'],
         need='مكاتب موزعة على الطوابق، مع فصل الإدارة والحسابات والضيوف والوصول إلى خدمة داخلية مشتركة.',
         delta='خدمة HTTPS فعلية ومحطة Linux للدعم؛ تخصيص منافذ Access وTrunk موثّق، مع مخطط توسعة للطوابق.',
         incident='قسم يعمل من طابق ولا يعمل من آخر: بدّل VLAN على منفذ مستخدم واحد ثم شخّص PVID وجدول الـTrunk.',
         limits='الطوابق توزيع منطقي؛ لا قياس لمسافات النحاس أو الألياف ولا محاكاة مصاعد أو تغطية لاسلكية.'),
    dict(slug='retail', title='متجر ومقر: عزل نقاط البيع وربط الفرع', en='Head office and retail store', count=25, sites=2, vlans=[10,20,30,50,99], roles=['INFRA','APP','OPS'], features=['pos'], sources=['firewall','vpn','guest'],
         need='المبيعات في الفرع تصل إلى خدمة داخلية محددة عبر VPN، ولا تصل إلى الإدارة أو أجهزة الضيوف.',
         delta='شبكة POS منفصلة، DHCP محلي بكل موقع، ونفق WireGuard بمفاتيح ينشئها المشغّل محليًا.',
         incident='الفرع يصل إلى عنوان المقر الخارجي لكن التطبيق لا يفتح: افحص handshake ثم allowed-address ثم مسار العودة وقاعدة TCP/443.',
         limits='لا أجهزة دفع أو بيانات بطاقات أو بنك حقيقي؛ ليست شهادة PCI DSS. صفحة HTTPS بديل اتصال لتطبيق الأعمال وليست نظام POS.'),
    dict(slug='warehouse', title='شركة توزيع: مكتب ومخزن وشبكة جرد', en='Distribution office and warehouse', count=35, sites=2, vlans=[10,20,30,50,55,99], roles=['INFRA','APP','OPS','NMS'], features=['files','inventory'], sources=['business','vpn','files','monitor'],
         need='ماسحات جرد بالمخزن تحتاج خدمة المخزون فقط، مع ملفات للحسابات وتجميع سجلات الشبكة في المقر.',
         delta='مراقبة Linux فعلية بـPrometheus، Syslog مركزي، وفصل أجهزة الجرد وملحقات الموقع.',
         incident='الجرد يعمل والملفات تتوقف: افحص TCP/443 مقابل TCP/445 بدل إعادة تشغيل الشبكة كلها.',
         limits='الماسحات والطابعات وCCTV هي نقاط IP اختبارية؛ لا باركود أو بث كاميرات أو WMS تجاري مثبت.'),
    dict(slug='clinics', title='مجموعة عيادات: فصل الأجهزة والبيانات', en='Clinic group segmentation', count=50, sites=2, vlans=[10,20,30,60,99], roles=['INFRA','APP','OPS','NMS'], features=['clinical'], sources=['health','firewall','vpn','monitor'],
         need='الاستقبال والأجهزة الطبية والضيوف مناطق مختلفة؛ الوصول المسموح لخدمة HTTPS فقط مع إدارة تقنية محصورة.',
         delta='مصفوفة وصول بحسب الوظيفة، وحالات منع من شبكة الضيوف والأجهزة إلى الإدارة، وسجل تغيير قابل للمراجعة.',
         incident='أجهزة الفحص لا ترى الخدمة بعد تغيير VLAN: ابدأ ببوابة الشبكة ثم DNS ثم المنفذ المحدد، ولا تفتح any-any.',
         limits='بيانات اصطناعية فقط؛ لا DICOM/PACS أو أجهزة طبية فعلية أو اعتماد HIPAA. تأهيل المعدات الطبية خارج نطاق GNS3.'),
    dict(slug='hotel', title='فندق صغير: الضيوف والتشغيل والإدارة', en='Hotel guest and operations network', count=65, sites=1, vlans=[10,20,30,55,99], roles=['INFRA','APP','OPS','NMS','GUEST-PROBE'], features=['hospitality'], sources=['guest','hotspot','vlan','firewall'],
         need='النزلاء يحتاجون خروجًا تجريبيًا دون الوصول للاستقبال أو السجلات أو ملحقات المبنى؛ التشغيل منفصل عن الإدارة.',
         delta='عميل Linux داخل شبكة الضيوف لاختبار HTTP فعلي، مع ملف HotSpot اختياري منفصل عن سياسة العزل الأساسية.',
         incident='الضيف يرى البوابة لكنه يصل لخادم داخلي: افحص ترتيب قواعد forward وقوائم الشبكات الخاصة، لا صفحة تسجيل الدخول فقط.',
         limits='لا RF أو Roaming أو تحكم AP أو عزل لاسلكي بين النزلاء. HotSpot اختياري غير مختبر، يحتاج ترخيصًا/Device-mode مناسبًا وشهادة لبيئة فعلية.'),
    dict(slug='call-center', title='مركز اتصال: فصل الصوت واختبار المكالمات', en='Call center and support branch', count=80, sites=2, vlans=[10,20,30,60,99], roles=['INFRA','APP','OPS','NMS','PBX','VOICE-PROBE'], features=['voice'], sources=['pbx','voip-nat','vpn','monitor'],
         need='موظفو الدعم يحتاجون التطبيق ومقاسم VoIP داخلية، دون نشر SIP للإِنترنت أو الخلط بين تسجيل الهاتف وحركة الصوت.',
         delta='Asterisk/PJSIP وعميل SIPp فعليان؛ فصل اختبارات SIP وRTP عن Ping، مع حسابات محلية غير منشورة.',
         incident='المكالمة تُنشأ بلا صوت: افحص RTP/UDP 10000–10100 والتقاط الحزم واتجاه العودة، لا تغيّر NAT عشوائيًا.',
         limits='VPCS المسمّى VOICE نقطة شبكة وليس هاتفًا. SIPp عميل اختبار منفصل. لا PSTN أو مزوّد SIP حقيقي ولا إثبات MOS/QoS.'),
    dict(slug='factory', title='مصنع: فصل IT وOT وصيانة مضبوطة', en='Factory IT/OT zones', count=110, sites=2, vlans=[10,20,30,70,99], roles=['INFRA','APP','OPS','NMS','OT-SIM','HIST','JUMP'], features=['ot'], sources=['ot','modbus','business','vpn'],
         need='قراءة بيانات تشغيل من منطقة OT عبر جامع محدد، مع منع مستخدمي المكتب والضيوف من TCP/502 وعدم منح OT خروجًا عامًا.',
         delta='خادم Modbus/TCP تجريبي للقراءة فقط، جامع قراءة فعلي، ومحطة صيانة مستقلة؛ لا ربط مباشر لشبكة المصنع بالإِنترنت.',
         incident='جامع القراءة متوقف بعد تعديل سياسة: افحص TCP/502 من HIST فقط ثم راجع السجل، ولا تختبر أدوات تعطيل على مصنع فعلي.',
         limits='OT-SIM ليس PLC ولا Safety Controller؛ سجلات ثابتة للتدريب، لا فيزياء عملية إنتاج أو تقييم سلامة. يمنع التطبيق على مصنع حي.'),
    dict(slug='dmz', title='شركة خدمات رقمية: DMZ ونشر آمن محدود', en='Public service DMZ and internal systems', count=150, sites=2, vlans=[10,20,30,55,99], roles=['INFRA','APP','OPS','NMS','DMZ','EXT-PROBE'], features=['dmz','files'], sources=['firewall','splitdns','vpn','monitor'],
         need='خدمة ويب واحدة منشورة للعميل الخارجي، وخدمات الشركة تبقى داخلية؛ الاختراق المفترض للـDMZ لا يمنح الوصول للملفات.',
         delta='عميل خارجي داخل مزوّد المحاكاة، DNAT لـ443 فقط، Split DNS وTLS ذاتي التوقيع للتدريب.',
         incident='الموقع يفتح من الخارج لا الداخل: افحص Split DNS ومسار العودة قبل تفعيل Hairpin NAT أو فتح منافذ إضافية.',
         limits='HTTPS صفحة اختبار وليست تطبيقًا تجاريًا محصّنًا. لا WAF/IDS أو اختبارات اختراق أو شهادة TLS عامة أو اتصال إِنترنت حقيقي.'),
    dict(slug='regional', title='شركة إقليمية: مقر وفرعان وتسليم تشغيلي', en='Regional company headquarters and two branches', count=200, sites=3, vlans=[10,20,30,50,60,99], roles=['INFRA','APP','OPS','NMS','PBX','VOICE-PROBE','DMZ','EXT-PROBE'], features=['dmz','voice','files','pos'], sources=['vpn','firewall','monitor','ha','wan'],
         need='توحيد خطة العناوين وربط مقر وفرعين، مع خدمات مشتركة وسجلات مركزية، واستمرار DHCP المحلي عند سقوط النفق.',
         delta='200 عقدة موصولة فعلًا مع حصر منافذ وسعات، اختبارات انقطاع VPN، إدارة تغيير وخطة تصدير واسترجاع وفجوات التوافر.',
         incident='فرع يفقد خدمة مشتركة بينما يتصفح اختبار المزوّد: افصل عطل VPN عن WAN، وطبّق rollback على تغيير واحد بدل إعادة بناء كل الأجهزة.',
         limits='بنية single-edge/single-firewall/single-core بكل موقع؛ ليست HA. ازدواج الطاقة/الإنترنت/الجدران ومزامنة الجلسات توسعة مخططة لا تنفيذًا مزعومًا.'),
]
# Business revision 2: department-aware sites, not round-robin copies of one tree.
SPECS += [
    dict(slug='legal',title='مكتب محاماة: ملفات قضايا وسرية الموارد البشرية',en='Legal practice and confidential case files',count=184,sites=2,vlans=[10,20,30,99],roles=['INFRA','APP','OPS','NMS'],features=['files'],sources=['firewall','files','vpn'],need='فريق القضايا يستعمل الملفات المشتركة؛ الرواتب وملفات HR لها مشاركات مصادق عليها مستقلة، والاستقبال لا يدير الخوادم.',delta='فصل الشبكة لا يعوّض صلاحيات الملفات: اختبر رفض مستخدم المالية لمشاركة HR حتى عند وصول TCP/445.',incident='موظف نُقل من الاستقبال إلى المحاسبة وما زال يملك صلاحيات قديمة: راجع المنفذ والحساب والمشاركة وسجل التغيير.',limits='مستندات اصطناعية وحسابات محلية؛ لا نظام إدارة قضايا تجاري أو AD أو إثبات امتثال قانوني.'),
    dict(slug='msp',title='مزود دعم تقني: مكتب خدمة وعميلان معزولان',en='Managed IT provider and two isolated customers',count=200,sites=3,vlans=[10,20,30,99],roles=['INFRA','APP','OPS','NMS','DMZ','EXT-PROBE'],features=['files','dmz'],sources=['vpn','firewall','monitor','splitdns'],need='خدمة العملاء تستقبل البلاغات؛ فريق IT يصل لمواقع العميلين عبر أنفاق منفصلة، ولا يستطيع عميل الوصول إلى الآخر.',delta='ثلاث خطط عناوين، فصل العملاء، بوابة HTTPS تجريبية عامة، وتسليم حسابات وأصول وتغيير لكل عميل.',incident='مهندس فتح مسارًا واسعًا بين العميلين أثناء الصيانة: احصر المصدر والوجهة، اختبر المنع وأعد التغيير المعتمد.',limits='لا تذاكر عملاء حقيقيين أو إدارة متعددة المستأجرين تجارية؛ البوابة بديل اتصال، وحسابات الدعم ليست PAM أو وصولًا معتمدًا.')
]
BUSINESS_LAYOUTS = ['suites','floors','retail','warehouse','clinic','hotel','pods','it-ot','dmz','regional','confidential','msp']
COUNTS = [36,48,60,72,84,96,112,128,144,168,184,200]
BUSINESS_ZONES = {
    'office':('استشارات مهنية','Professional consulting', ['استقبال موظف جديد وتخصيص VLAN حسب القسم','اختبار طباعة الموارد البشرية ومشاركة الملفات ثم تسليم سجل الأصول']),
    'multi-floor':('استوديو هندسي بثلاثة طوابق','Three-floor engineering studio',['نقل فريق التصميم إلى طابق آخر دون تغيير شبكة القسم','تشخيص منفذ Trunk ناقص ومقارنة طباعة المخططات مع اتصال الملفات']),
    'retail':('شركة تجزئة ومقر ومتجر','Retail headquarters and store',['افتتاح صندوق بيع واختبار وصوله للتطبيق فقط','فصل عطل الطابعة عن التطبيق وعن نفق الفرع']),
    'warehouse':('موزع جملة ومخزن وشحن','Wholesale distribution, warehouse and dispatch',['إضافة جهاز جرد وطابعة ملصقات في منطقة التشغيل','معالجة تعطل الجرد مع إبقاء صلاحيات المالية مستقلة']),
    'clinics':('عيادات واستقبال ومختبر','Outpatient clinics, reception and laboratory',['فصل الاستقبال والمختبر عن الموارد البشرية والضيوف','اختبار الوصول لخدمة العيادة بلا بيانات مرضى حقيقية']),
    'hotel':('فندق واستقبال وحجوزات وخدمات','Hotel front desk, reservations and facilities',['تجهيز محطة الاستقبال والهاتف والطابعة المشتركة','رفض وصول النزلاء إلى التشغيل ومراجعة منفذ جهاز صيانة']),
    'call-center':('مركز خدمة عملاء وفرق ومشرفين','Customer contact center with teams and supervisors',['تسجيل هاتف SIP واختبار الإشارة دون ادعاء جودة الصوت','فصل بلاغ التطبيق عن تسجيل الهاتف ورفع تصعيد موثق']),
    'factory':('مصنع وإدارة وصيانة OT','Manufacturing, administration and OT maintenance',['طلب صيانة محصور من جامع القراءة إلى Modbus','اختبار منع مستخدم المكتب من OT قبل إغلاق التغيير']),
    'dmz':('تجارة إلكترونية وخدمة عملاء','E-commerce, public portal and customer service',['نشر HTTPS في DMZ على منفذ مستقل للجدار','اختبار مسار خارجي ثم Split DNS الداخلي دون فتح الملفات']),
    'regional':('شركة مقاولات ومقر وفرعان','Contracting headquarters and two branches',['تجهيز مكتب مشروع جديد بخطة عناوين معتمدة','تسليم مسار الطباعة والصوت والتطبيق واختبار تعطل النفق']),
    'legal':('شراكة محاماة ومكتب ملفات','Legal partnership and document office',['إضافة موظف ومشاركة قسم بحساب مصادق عليه','اختبار رفض حساب المالية لمجلد HR وتوثيق إلغاء الوصول']),
    'msp':('مزود خدمات تقنية وعميلان','IT service provider and two customers',['فتح طلب تغيير للعميل A دون لمس العميل B','اختبار منع الاتصال بين العميلين وتسليم سجل الصلاحيات'])
}
for item, count, layout in zip(SPECS,COUNTS,BUSINESS_LAYOUTS):
    item['count']=count;item['layout']=layout;item['revision']='business-v2'
    item['vlans']=sorted(set(item['vlans']+[10,20,21,22,23,24,30,56,60,99]))
    if item['slug']=='clinics':item['vlans']=sorted(set(item['vlans']+[65]))
    item['delta']=item['delta'].replace('200 عقدة',str(count)+' عقدة')
    item['limits']=item['limits'].replace('الماسحات والطابعات وCCTV هي نقاط IP اختبارية','الماسحات وCCTV نقاط IP اختبارية؛ الطباعة CUPS إلى ملف')
    item['roles']=list(dict.fromkeys(item['roles']+['INFRA','APP','OPS','PBX','SIP-PHONE','PRINTER']))
    item['features']=list(dict.fromkeys(item['features']+['voice','printing','departments','files']))
    if item['slug']=='warehouse':item['roles'].append('LABEL-PRINTER')
    item['sources']=list(dict.fromkeys(item['sources']+['printing','pbx','files']))
    item['businessAr'],item['businessEn'],item['workOrders']=BUSINESS_ZONES[item['slug']]
    item['limits']+=' الطباعة خدمة CUPS إلى ملف وليست طابعة ورقية؛ الهاتف عميل SIPp برتوكولي وليس جهازًا ماديًا. نقاط VPCS تمثل اتصال الحواسيب فقط.'
SOURCES['printing']=('OpenPrinting CUPS — network printing and policies','https://openprinting.github.io/cups/doc/network.html','توثيق المشروع','IPP على TCP/631 وطابور طباعة مضبوط؛ ملف الإخراج يختبر قبول مهمة لا الورق أو تعريف طابعة فعلية.')
VLAN_NAMES = {10:'SALES',20:'FINANCE',21:'ACCOUNTING',22:'HR',23:'EXECUTIVE',24:'CUSTOMER-SERVICE',30:'GUEST',40:'SERVERS',50:'POS-INVENTORY',55:'FACILITIES',56:'PRINT',57:'CCTV',60:'VOICE',65:'CLINICAL',70:'OT',80:'DMZ',99:'IT'}
DEPARTMENTS = {
    10:('المبيعات والتشغيل','Sales and operations'),20:('المالية','Finance'),21:('المحاسبة','Accounting'),22:('الموارد البشرية','Human resources'),23:('الإدارة التنفيذية','Executive office'),24:('خدمة العملاء','Customer service'),30:('الضيوف','Guests'),40:('الخوادم الداخلية','Internal servers'),50:('البيع والجرد','POS and inventory'),55:('مرافق الموقع','Site facilities'),56:('الطباعة','Printing'),57:('الأمن والكاميرات التمثيلية','CCTV and synthetic NVR'),60:('الاتصالات','Telephony'),65:('الاستقبال والأجهزة السريرية التمثيلية','Reception and clinical connectivity fixtures'),70:('التشغيل الصناعي','Industrial operations'),80:('الخدمات العامة المعزولة','Public DMZ'),99:('تقنية المعلومات','Information technology')
}
for index,item in enumerate(SPECS):
    item['revision']='business-v3';item['equipmentIndex']=index
    item['delta']=item['delta'].replace(str(COUNTS[index])+' عقدة','أجهزة المواقع')
    item['roles']=list(dict.fromkeys(item['roles']+['CAMERA','NVR']))
    item['delta']+=' هواتف موزعة داخل أقسام المكتب وطابعتان على الأقل وكاميرات مداخل وممرات بكل موقع، مع NVR تجريبي في المقر.'
    item['limits']+=' الكاميرات تبث إطارات JPEG اصطناعية عبر HTTP/MJPEG؛ NVR يجمع صورًا ثابتة، لا RTSP/ONVIF أو تسجيل فيديو أمني معتمد أو PoE.'

ROLE_VLANS = {'CAMERA':57,'NVR':57,'INFRA':40,'APP':40,'OPS':99,'NMS':99,'PBX':60,'VOICE-PROBE':60,'OT-SIM':70,'HIST':40,'JUMP':99,'DMZ':80,'GUEST-PROBE':30,'EXT-PROBE':0,'PRINTER':56,'LABEL-PRINTER':56,'SIP-PHONE':60}
ROLE_HOSTS = {'CAMERA':10,'NVR':20,'INFRA':10,'APP':20,'OPS':50,'NMS':20,'PBX':10,'VOICE-PROBE':50,'OT-SIM':10,'HIST':30,'JUMP':30,'DMZ':10,'GUEST-PROBE':50,'EXT-PROBE':10,'PRINTER':10,'LABEL-PRINTER':11,'SIP-PHONE':51}
LINUX_IMAGE = 'enterprise-ubuntu24-business-v2.qcow2'
PACKAGES = ['nginx','dnsmasq','chrony','samba','smbclient','rsyslog','prometheus','prometheus-node-exporter','asterisk','sip-tester','nftables','curl','dnsutils','tcpdump','netcat-openbsd','openssl','python3','cups-daemon','cups-client','cups-ipp-utils']
