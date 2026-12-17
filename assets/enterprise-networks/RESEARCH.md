# منهج البحث وحدوده

- تمت مراجعة محتوى مراجع الموردين والمشروعات الرسمية وملخصات منشورات NIST، ومحتوى ثلاثة نقاشات MikroTik علنية وإجابات Network Engineering المذكورة أدناه. لم تُراجع كل صفحة من كل معيار أو كل شبكة منشأة حقيقية.
- هذه سيناريوهات تركيبية مبنية على أنماط منشورة؛ لا ندّعي أنها الشبكة الفعلية الكاملة لمؤسسة مسماة، أو أن آراء المنتديات أفضل ممارسة معتمدة.
- Reddit أعاد HTTP 403. صفحة Telegram العلنية التي أمكن طلبها أعادت صفحة تواصل بلا محتوى نقاش؛ لم نصل لمجموعات خاصة أو نستخدمها مصدرًا. لا يوجد ادعاء بحث شامل لكل الإِنترنت.
- رابط CISA الأول أعاد 404، وصفحة PCI أعادت قائمة أسئلة بلا المقال المطلوب؛ استُبعدا بدل الاستشهاد بمحتوى لم يُقرأ. صفحة Samba wiki أعادت 429؛ استُخدم توثيق Ubuntu المتاح بدلًا منها.
- فُصل التوثيق التنفيذي لـRouterOS عن مراجع التصميم لـOPNsense/Netgate؛ لم تُنسخ أوامر منتج إلى منتج آخر. كل المشاريع الحالية تعمل داخل GNS3 دون Cisco. المشروع 13 إعادة تنفيذ كاملة لشبكة المستخدم باستخدام CHR وVPCS؛ مواد Packet Tracer السابقة محفوظة خصوصيًا ولا تُعد أدلة GNS3. فحوصه الوظيفية مرتبطة ببصمة مصدره ولا تنطبق على بقية المشاريع.
- NIST مرجع رسمي للمبادئ والمخاطر، وليس تصديقًا على المختبر أو إثبات امتثال. المثال الصناعي لا يثبت سلامة عملية تشغيلية.
- ملفات المصدر والمخططات والاختبارات المتوقعة ليست دليل تشغيل. لا تنطبق سجلات اختبار المختبرات القديمة على هذه المجموعة.

### NIST SP 800-41 Rev.1 — firewall policy
- النوع: رسمي
- الرابط: https://csrc.nist.gov/pubs/sp/800/41/r1/final
- ما أُخذ منه: سياسة مكتوبة، فصل مناطق الثقة، واختبار القواعد؛ مرجع مبادئ قديم لا وصفة منتجات حديثة.

### MikroTik — Bridge VLAN Table
- النوع: توثيق الشركة المصنّعة
- الرابط: https://help.mikrotik.com/docs/spaces/ROS/pages/28606465/Bridge+VLAN+Table
- ما أُخذ منه: Tagged/Untagged وPVID وCPU port وIngress filtering، لا مجرد إنشاء VLAN IDs.

### MikroTik forum — Help on designing Mikrotik network
- النوع: تجربة مجتمع
- الرابط: https://forum.mikrotik.com/t/help-on-designing-mikrotik-network/153462
- ما أُخذ منه: مبنى ثلاثة طوابق ومكاتب مستأجرة؛ ضرورة منع الوصول المتبادل مع امتداد VLAN عبر السويتشات.

### MikroTik forum — Implementing a VLAN solution
- النوع: تجربة مجتمع
- الرابط: https://forum.mikrotik.com/t/implementing-a-vlan-solution/267203
- ما أُخذ منه: كاتب النقاش يصف مكتبًا وموقع إنتاج ووصلة ألياف؛ أهم اقتراح: حصر الأجهزة وبناء مصفوفة اتصال قبل تكثير VLANs.

### MikroTik forum — CRS or CSS for small business?
- النوع: آراء مجتمع متعارضة
- الرابط: https://forum.mikrotik.com/t/is-crs-or-css-the-better-choice-for-small-business-networks/272098
- ما أُخذ منه: اختيار السويتش بحسب المنافذ وPoE والإدارة، وليس بحسب عدد المستخدمين وحده. لا نعتمد التخمينات عن تاريخ تصنيع الأجهزة.

### OPNsense — Guest network
- النوع: توثيق مصنّع
- الرابط: https://docs.opnsense.org/manual/how-tos/guestnet.html
- ما أُخذ منه: فصل الضيوف عن الإدارة والموارد الداخلية؛ مرجع تصميم وليس صيغة أوامر RouterOS.

### MikroTik — WireGuard
- النوع: توثيق الشركة المصنّعة
- الرابط: https://help.mikrotik.com/docs/spaces/ROS/pages/69664792/WireGuard
- ما أُخذ منه: المفتاح العام وAllowed addresses ومسارات العودة وقواعد input/forward؛ لا تنشر المفتاح الخاص.

### Ubuntu Server — Samba file server
- النوع: توثيق التوزيعة
- الرابط: https://documentation.ubuntu.com/server/how-to/samba/file-server/
- ما أُخذ منه: مشاركة ملفات فعلية؛ مثال المصدر يسمح بالضيف، لكن مشروعنا يستخدم مستخدمًا ومصادقة ولا ينسخ guest ok=yes.

### NIST SP 800-66 Rev.2 — health information security
- النوع: رسمي
- الرابط: https://csrc.nist.gov/pubs/sp/800/66/r2/final
- ما أُخذ منه: حماية البيانات الصحية وإدارة المخاطر. الاسترشاد لا يعني امتثال HIPAA أو اعتماد منشأة صحية.

### MikroTik — HotSpot captive portal
- النوع: توثيق الشركة المصنّعة
- الرابط: https://help.mikrotik.com/docs/spaces/ROS/pages/56459266/HotSpot+-+Captive+portal
- ما أُخذ منه: HotSpot ميزة مستقلة عن VLAN وعن تغطية Wi-Fi. تفعيلها اختياري بعد اختبار العزل، وليس شهادة جاهزية بوابة فندق.

### Asterisk — res_pjsip configuration examples
- النوع: توثيق المشروع
- الرابط: https://docs.asterisk.org/Configuration/Channel-Drivers/SIP/Configuring-res_pjsip/res_pjsip-Configuration-Examples/
- ما أُخذ منه: Endpoints وAuth وAOR وIdentify؛ لا نفترض أن Ping يثبت مكالمة أو صوتًا ثنائي الاتجاه.

### Netgate — NAT for VoIP phones
- النوع: توثيق مصنّع
- الرابط: https://docs.netgate.com/pfsense/en/latest/recipes/nat-voip-phones.html
- ما أُخذ منه: أعراض الصوت أحادي الاتجاه وUDP/NAT تعتمد على المزود؛ لا ننسخ استثناء static-port لكل SIP دون تشخيص.

### Prometheus — Node Exporter
- النوع: توثيق المشروع
- الرابط: https://prometheus.io/docs/guides/node-exporter/
- ما أُخذ منه: جمع مؤشرات Linux واختبار up؛ لا نسمّي مجرد Netwatch منصة مراقبة مركزية.

### NIST SP 800-82 Rev.3 — OT security
- النوع: رسمي
- الرابط: https://csrc.nist.gov/pubs/sp/800/82/r3/final
- ما أُخذ منه: فصل IT/OT وتقييد الصيانة ومراعاة السلامة والتوافر. الخادم التجريبي لا يحاكي عملية صناعية أو PLC حقيقيًا.

### Network Engineering — industrial addressing discussion
- النوع: إجابات مجتمع
- الرابط: https://networkengineering.stackexchange.com/questions/63517
- ما أُخذ منه: عزل وحدات Modbus خلف بوابة وتجميع القراءة؛ تجنّب العناوين المكررة. ليس تدقيقًا لشبكة مصنع.

### Netgate — NAT reflection / Split DNS
- النوع: توثيق مصنّع
- الرابط: https://docs.netgate.com/pfsense/en/latest/nat/reflection.html
- ما أُخذ منه: Split DNS يقلل الحاجة إلى Hairpin NAT عند الوصول الداخلي إلى خدمة منشورة.

### Netgate — High availability recipe
- النوع: توثيق مصنّع
- الرابط: https://docs.netgate.com/pfsense/en/latest/recipes/high-availability.html
- ما أُخذ منه: الـHA يحتاج مزامنة حالة واختبار تحويل وفهم مسار الطبقة الثانية؛ راوتران بجوار بعضهما لا يكفيان. هذه الحزم لا تدّعي تنفيذ HA.

### MikroTik — WAN backup / recursive routing
- النوع: توثيق الشركة المصنّعة
- الرابط: https://help.mikrotik.com/docs/spaces/ROS/pages/26476608/Failover+WAN+Backup
- ما أُخذ منه: فحص Gateway وحده لا يثبت وصول الإنترنت. ازدواج WAN مرحلة توسعة موثقة، غير منفذة في النسخة الأساسية.

### OpenPrinting CUPS — network printing and policies
- النوع: توثيق المشروع
- الرابط: https://openprinting.github.io/cups/doc/network.html
- ما أُخذ منه: IPP على TCP/631 وطابور طباعة مضبوط؛ ملف الإخراج يختبر قبول مهمة لا الورق أو تعريف طابعة فعلية.