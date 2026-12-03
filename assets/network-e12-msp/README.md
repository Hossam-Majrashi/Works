# مزود دعم تقني: مكتب خدمة وعميلان معزولان / Managed IT provider and two isolated customers

## الصفة وحالة التحقق
نموذج محاكاة لشبكة شركة مبني على مراجع علنية؛ ليس عملًا منفذًا لعميل ولا نسخة مصدّقة لشبكة منشأة بعينها. **القبول الشامل لهذه المجموعة غير مكتمل.** الفحوص الوظيفية الأساسية، إن وُجد سجل مطابق للمصدر الحالي، مذكورة في `verification.json` ولا تثبت بقية الاختبارات أو الاعتماد الأمني. لا تُنقل نتائج المختبرات القديمة إلى هذه التصاميم. الصورة shot1.png لقطة فعلية من GNS3 لأجهزة متوقفة؛ لا تثبت وحدها المرور أو نجاح الخدمات.

## احتياج العمل
خدمة العملاء تستقبل البلاغات؛ فريق IT يصل لمواقع العميلين عبر أنفاق منفصلة، ولا يستطيع عميل الوصول إلى الآخر.

## ما يميز هذا المشروع
ثلاث خطط عناوين، فصل العملاء، بوابة HTTPS تجريبية عامة، وتسليم حسابات وأصول وتغيير لكل عميل. هواتف موزعة داخل أقسام المكتب وطابعتان على الأقل وكاميرات مداخل وممرات بكل موقع، مع NVR تجريبي في المقر.

## المسار والأدوار
`LAB-ISP → SITE-EDGE → SITE-FW → SITE-CORE → SITE-ACC → endpoints / servers`
- EDGE جهاز مستقل: راوتر تسليم المزوّد، مسار افتراضي ومسار إلى Firewall. ليس جدارًا وهميًا بجوار الراوتر نفسه.
- Firewall: MikroTik CHR / RouterOS 7.20.4، State tracking وNAT وسياسة IPv4 بين المناطق. ليس NGFW أو IPS.
- Core: تحويل Layer 2؛ بوابات VLAN على Firewall لضمان مرور الاتصال الموجّه عبر السياسة.
- Access: منافذ مستخدمين Untagged + Uplink Tagged؛ 16 مضيفًا كحد أقصى لكل سويتش. سويتشات CHR تحاكي Bridge برمجيًا، لا ASIC أو PoE.
- Linux: Ubuntu 24.04 QEMU، خدمات فعلية حسب الدور؛ تثبّت الحزم مرة في صورة أساس ثم تعمل الأدوار دون تنزيل وقت تشغيل الشبكة المعزولة.
- VPCS نقاط اختبار IP؛ ليست حواسيب Windows أو هواتف أو كاميرات فعلية.

**220 جهازًا شاملًا جميع الأنواع**: 34 CHR، 33 Linux، والباقي VPCS. لا Cisco.

| الموقع | نقاط VPCS | سويتشات Access | WAN تجريبي للجدار |
|---|---:|---:|---|
| HQ | 77 | 12 | 203.0.113.6 |
| BR1 | 38 | 6 | 203.0.113.10 |
| BR2 | 38 | 6 | 203.0.113.14 |

## الموارد
RAM المخصص للآلات ≈ 32.5 GiB، وتقدير أولي للمضيف ≥ 46 GiB مع هامش؛ ليس ضمان أداء أو قياسًا. شغّل مشروعًا واحدًا، ويمكنك تشغيل عينة أجهزة المستخدمين أولًا. صورة Ubuntu الأساسية 12 GiB افتراضيًا مع Linked clones؛ مساحة القرص الفعلية تنمو. CHR المجاني محدود إلى 1 Mbps upload لكل واجهة؛ لا نتائج Throughput أو MOS إنتاجية.

## تهيئة الصور ونسخة العمل الخاصة
المتطلبات: GNS3 2.2.x، QEMU، qemu-img، VPCS، openssl وgenisoimage أو xorriso، Python 3.11+ واتصال لتنزيل الصور وبناء صورة الأساس. لا حاجة لتعديل مصدر GNS3 الموجود عندك.
```bash
python3 prepare-chr.py
python3 prepare-project.py --base-only
python3 prepare-project.py
```
- صورة CHR من المورد وفق رخصته، وصورة Ubuntu الرسمية مع تحقق SHA256SUMS عبر HTTPS؛ لا نعيد توزيع أقراص المورد.
- بناء Ubuntu يستخدم QEMU user-mode NAT فقط لتنزيل الحزم، وليس ربطًا بشبكة شركتك. إصدار الحزم يتغير مع مستودعات Ubuntu؛ سجل البناء المحلي يحفظ checksum وقائمة الحزم، والنسخ الدقيقة داخل الآلة في `/var/lib/cv-base-packages.txt`.
- النسخة الجديدة تحفظ افتراضيًا في `~/GNS3/projects/enterprise-labs-v3/e12-msp`. يمنع السكربت الكتابة في assets أو فوق مجلد موجود. المشاريع السابقة لا تُحذف.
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
مهندس فتح مسارًا واسعًا بين العميلين أثناء الصيانة: احصر المصدر والوجهة، اختبر المنع وأعد التغيير المعتمد.

## الحدود والفجوات قبل الإنتاج
لا تذاكر عملاء حقيقيين أو إدارة متعددة المستأجرين تجارية؛ البوابة بديل اتصال، وحسابات الدعم ليست PAM أو وصولًا معتمدًا. الطباعة خدمة CUPS إلى ملف وليست طابعة ورقية؛ الهاتف عميل SIPp برتوكولي وليس جهازًا ماديًا. نقاط VPCS تمثل اتصال الحواسيب فقط. الكاميرات تبث إطارات JPEG اصطناعية عبر HTTP/MJPEG؛ NVR يجمع صورًا ثابتة، لا RTSP/ONVIF أو تسجيل فيديو أمني معتمد أو PoE.

مراجعة مستقلة قبل الإنتاج تشمل: capacity sizing، توافق التطبيقات، DHCP snooping/802.1X إن دُعما، نسخ احتياطي خارج الموقع ومشفّر، مراقبة وتنبيه فعلي، جرد منافذ وأصول، شهادات TLS موثوقة، تحديثات، حسابات فردية وRBAC، IPv6 مصمم بدل تعطيله، حماية طبقة ثانية، اعتماد HA والطاقة وإجراءات السلامة عند الحاجة. انظر `RUNBOOK.md`.

## ملفات التسليم
- `e12-msp.gns3`: الأجهزة والروابط الفعلية، لا تشغيل تلقائي شامل.
- `configs/` و`services/`: إعدادات الأجهزة والخدمات، ودليل القراءة `commands-guide.txt`؛ لا تلصق دليل المطالبات في الطرفية.
- `addresses.csv` و`wiring.txt` و`access-matrix.csv`: عناوين، توصيل طرف لطرف، وسياسة.
- `acceptance-tests.json` و`results-template.csv`: اختبارات متوقعة وقالب نتائج فارغ، لا نجاح مخترع.
- `SOURCES.md`: المصادر مع قرار التصميم وما هو رسمي وما هو رأي منتدى.
- `PACKET-WALK.md`: تتبع طلب مسموح وممنوع عبر Access/Core/Firewall وNAT أو VPN والخادم.


## الهواتف والطابعات والكاميرات — أجهزة متصلة داخل المخطط

توجد هواتف بجوار حواسيب أقسام المكتب وطابعات مشتركة للمالية وHR أو الاستقبال. الموقع الفيزيائي لا يغير VLAN الخدمة: الصوت 60 والطباعة 56 والكاميرات 57. سويتش المكتب يحمل VLAN البيانات والصوت والطباعة بمنافذ Access مستقلة، وليس هاتفًا أو طابعة مرسومة بلا وصلة.

| الجهاز | الدور | القسم الفيزيائي | VLAN الخدمة | العنوان | الامتداد |
|---|---|---|---|---|---|
| `HQ-PHONE-SALES` | `SIP-PHONE` | المبيعات والتشغيل | 60 | `10.1.60.60` | 1110 |
| `HQ-PHONE-FINANCE` | `SIP-PHONE` | المالية | 60 | `10.1.60.61` | 1120 |
| `HQ-PRINTER` | `PRINTER` | المالية | 56 | `10.1.56.10` | — |
| `HQ-PHONE-ACCT` | `SIP-PHONE` | المحاسبة | 60 | `10.1.60.62` | 1121 |
| `HQ-PHONE-HR` | `SIP-PHONE` | الموارد البشرية | 60 | `10.1.60.63` | 1122 |
| `HQ-PRINTER-HR` | `PRINTER` | الموارد البشرية | 56 | `10.1.56.12` | — |
| `HQ-PHONE-EXEC` | `SIP-PHONE` | الإدارة التنفيذية | 60 | `10.1.60.64` | 1123 |
| `HQ-SIP-PHONE` | `SIP-PHONE` | خدمة العملاء | 60 | `10.1.60.51` | 1001 |
| `HQ-CAMERA-ENTRY` | `CAMERA` | الأمن والكاميرات التمثيلية | 57 | `10.1.57.10` | — |
| `HQ-NVR` | `NVR` | الأمن والكاميرات التمثيلية | 57 | `10.1.57.20` | — |
| `HQ-CAMERA-HALL` | `CAMERA` | الأمن والكاميرات التمثيلية | 57 | `10.1.57.11` | — |
| `HQ-PHONE-IT` | `SIP-PHONE` | تقنية المعلومات | 60 | `10.1.60.66` | 1199 |
| `BR1-PHONE-SALES` | `SIP-PHONE` | المبيعات والتشغيل | 60 | `10.2.60.60` | 1210 |
| `BR1-PRINTER` | `PRINTER` | المبيعات والتشغيل | 56 | `10.2.56.10` | — |
| `BR1-SIP-PHONE` | `SIP-PHONE` | خدمة العملاء | 60 | `10.2.60.51` | 1002 |
| `BR1-PRINTER-OFFICE` | `PRINTER` | خدمة العملاء | 56 | `10.2.56.12` | — |
| `BR1-CAMERA-ENTRY` | `CAMERA` | الأمن والكاميرات التمثيلية | 57 | `10.2.57.10` | — |
| `BR1-CAMERA-HALL` | `CAMERA` | الأمن والكاميرات التمثيلية | 57 | `10.2.57.11` | — |
| `BR1-PHONE-IT` | `SIP-PHONE` | تقنية المعلومات | 60 | `10.2.60.62` | 1299 |
| `BR2-PHONE-SALES` | `SIP-PHONE` | المبيعات والتشغيل | 60 | `10.3.60.60` | 1310 |
| `BR2-PRINTER` | `PRINTER` | المبيعات والتشغيل | 56 | `10.3.56.10` | — |
| `BR2-SIP-PHONE` | `SIP-PHONE` | خدمة العملاء | 60 | `10.3.60.51` | 1003 |
| `BR2-PRINTER-OFFICE` | `PRINTER` | خدمة العملاء | 56 | `10.3.56.12` | — |
| `BR2-CAMERA-ENTRY` | `CAMERA` | الأمن والكاميرات التمثيلية | 57 | `10.3.57.10` | — |
| `BR2-CAMERA-HALL` | `CAMERA` | الأمن والكاميرات التمثيلية | 57 | `10.3.57.11` | — |
| `BR2-PHONE-IT` | `SIP-PHONE` | تقنية المعلومات | 60 | `10.3.60.62` | 1399 |

الكاميرات تبث JPEG/MJPEG اصطناعيًا على TCP/8080؛ جامع NVR في `10.1.57.20:8081` يسحب صورًا ثابتة. يسمح NVR إلى الكاميرات وIT إلى الإدارة، ويمنع خروج CCTV العام. حماية الخادم تمنع الوصول غير المخول داخل VLAN نفسها. لا تصوير أشخاص أو PoE أو RTSP/ONVIF أو ضمان تسجيل فيديو أمني.


## أقسام الشركة وحصر الأجهزة

| الموقع | القسم | VLAN | Access | الأجهزة |
|---|---|---|---|---|
| HQ | المبيعات والتشغيل | 10 | HQ-ACC01-SALES | HQ-PHONE-SALES, HQ-SALES-PC01, HQ-SALES-PC02, HQ-SALES-PC03, HQ-SALES-PC04, HQ-SALES-PC05, HQ-SALES-PC06, HQ-SALES-PC07, HQ-SALES-PC08, HQ-SALES-PC09 |
| HQ | المالية | 20 | HQ-ACC02-FINANCE | HQ-PHONE-FINANCE, HQ-PRINTER, HQ-FINANCE-PC01, HQ-FINANCE-PC02, HQ-FINANCE-PC03, HQ-FINANCE-PC04, HQ-FINANCE-PC05, HQ-FINANCE-PC06, HQ-FINANCE-PC07, HQ-FINANCE-PC08, HQ-FINANCE-PC09 |
| HQ | المحاسبة | 21 | HQ-ACC03-ACCOUNTING | HQ-PHONE-ACCT, HQ-ACCOUNTING-PC01, HQ-ACCOUNTING-PC02, HQ-ACCOUNTING-PC03, HQ-ACCOUNTING-PC04, HQ-ACCOUNTING-PC05, HQ-ACCOUNTING-PC06, HQ-ACCOUNTING-PC07, HQ-ACCOUNTING-PC08, HQ-ACCOUNTING-PC09 |
| HQ | الموارد البشرية | 22 | HQ-ACC04-HR | HQ-PHONE-HR, HQ-PRINTER-HR, HQ-HR-PC01, HQ-HR-PC02, HQ-HR-PC03, HQ-HR-PC04, HQ-HR-PC05, HQ-HR-PC06, HQ-HR-PC07, HQ-HR-PC08, HQ-HR-PC09 |
| HQ | الإدارة التنفيذية | 23 | HQ-ACC05-EXECUTIVE | HQ-PHONE-EXEC, HQ-EXECUTIVE-PC01, HQ-EXECUTIVE-PC02, HQ-EXECUTIVE-PC03, HQ-EXECUTIVE-PC04, HQ-EXECUTIVE-PC05, HQ-EXECUTIVE-PC06, HQ-EXECUTIVE-PC07, HQ-EXECUTIVE-PC08, HQ-EXECUTIVE-PC09 |
| HQ | خدمة العملاء | 24 | HQ-ACC06-CUSTOMER-SERVICE | HQ-SIP-PHONE, HQ-CUSTOMER-SERVICE-PC01, HQ-CUSTOMER-SERVICE-PC02, HQ-CUSTOMER-SERVICE-PC03, HQ-CUSTOMER-SERVICE-PC04, HQ-CUSTOMER-SERVICE-PC05, HQ-CUSTOMER-SERVICE-PC06, HQ-CUSTOMER-SERVICE-PC07, HQ-CUSTOMER-SERVICE-PC08 |
| HQ | الضيوف | 30 | HQ-ACC07-GUEST | HQ-GUEST-PC01, HQ-GUEST-PC02, HQ-GUEST-PC03, HQ-GUEST-PC04, HQ-GUEST-PC05, HQ-GUEST-PC06, HQ-GUEST-PC07, HQ-GUEST-PC08 |
| HQ | الخوادم الداخلية | 40 | HQ-ACC08-SERVERS | HQ-INFRA, HQ-APP |
| HQ | الأمن والكاميرات التمثيلية | 57 | HQ-ACC09-CCTV | HQ-CAMERA-ENTRY, HQ-NVR, HQ-CAMERA-HALL |
| HQ | الاتصالات | 60 | HQ-ACC10-VOICE | HQ-VOICE-PC01, HQ-VOICE-PC02, HQ-VOICE-PC03, HQ-VOICE-PC04, HQ-VOICE-PC05, HQ-VOICE-PC06, HQ-VOICE-PC07, HQ-VOICE-PC08, HQ-PBX |
| HQ | الخدمات العامة المعزولة | 80 | HQ-ACC11-DMZ | HQ-DMZ |
| HQ | تقنية المعلومات | 99 | HQ-ACC12-IT | HQ-PHONE-IT, HQ-IT-PC01, HQ-IT-PC02, HQ-IT-PC03, HQ-IT-PC04, HQ-IT-PC05, HQ-IT-PC06, HQ-IT-PC07, HQ-IT-PC08, HQ-OPS, HQ-NMS |
| BR1 | المبيعات والتشغيل | 10 | BR1-ACC01-SALES | BR1-PHONE-SALES, BR1-PRINTER, BR1-SALES-PC01, BR1-SALES-PC02, BR1-SALES-PC03, BR1-SALES-PC04, BR1-SALES-PC05, BR1-SALES-PC06, BR1-SALES-PC07, BR1-SALES-PC08 |
| BR1 | خدمة العملاء | 24 | BR1-ACC02-CUSTOMER-SERVICE | BR1-SIP-PHONE, BR1-PRINTER-OFFICE, BR1-CUSTOMER-SERVICE-PC01, BR1-CUSTOMER-SERVICE-PC02, BR1-CUSTOMER-SERVICE-PC03, BR1-CUSTOMER-SERVICE-PC04, BR1-CUSTOMER-SERVICE-PC05, BR1-CUSTOMER-SERVICE-PC06, BR1-CUSTOMER-SERVICE-PC07, BR1-CUSTOMER-SERVICE-PC08 |
| BR1 | الضيوف | 30 | BR1-ACC03-GUEST | BR1-GUEST-PC01, BR1-GUEST-PC02, BR1-GUEST-PC03, BR1-GUEST-PC04, BR1-GUEST-PC05, BR1-GUEST-PC06, BR1-GUEST-PC07, BR1-GUEST-PC08 |
| BR1 | الأمن والكاميرات التمثيلية | 57 | BR1-ACC04-CCTV | BR1-CAMERA-ENTRY, BR1-CAMERA-HALL |
| BR1 | الاتصالات | 60 | BR1-ACC05-VOICE | BR1-VOICE-PC01, BR1-VOICE-PC02, BR1-VOICE-PC03, BR1-VOICE-PC04, BR1-VOICE-PC05, BR1-VOICE-PC06, BR1-VOICE-PC07 |
| BR1 | تقنية المعلومات | 99 | BR1-ACC06-IT | BR1-PHONE-IT, BR1-IT-PC01, BR1-IT-PC02, BR1-IT-PC03, BR1-IT-PC04, BR1-IT-PC05, BR1-IT-PC06, BR1-IT-PC07 |
| BR2 | المبيعات والتشغيل | 10 | BR2-ACC01-SALES | BR2-PHONE-SALES, BR2-PRINTER, BR2-SALES-PC01, BR2-SALES-PC02, BR2-SALES-PC03, BR2-SALES-PC04, BR2-SALES-PC05, BR2-SALES-PC06, BR2-SALES-PC07, BR2-SALES-PC08 |
| BR2 | خدمة العملاء | 24 | BR2-ACC02-CUSTOMER-SERVICE | BR2-SIP-PHONE, BR2-PRINTER-OFFICE, BR2-CUSTOMER-SERVICE-PC01, BR2-CUSTOMER-SERVICE-PC02, BR2-CUSTOMER-SERVICE-PC03, BR2-CUSTOMER-SERVICE-PC04, BR2-CUSTOMER-SERVICE-PC05, BR2-CUSTOMER-SERVICE-PC06, BR2-CUSTOMER-SERVICE-PC07, BR2-CUSTOMER-SERVICE-PC08 |
| BR2 | الضيوف | 30 | BR2-ACC03-GUEST | BR2-GUEST-PC01, BR2-GUEST-PC02, BR2-GUEST-PC03, BR2-GUEST-PC04, BR2-GUEST-PC05, BR2-GUEST-PC06, BR2-GUEST-PC07, BR2-GUEST-PC08 |
| BR2 | الأمن والكاميرات التمثيلية | 57 | BR2-ACC04-CCTV | BR2-CAMERA-ENTRY, BR2-CAMERA-HALL |
| BR2 | الاتصالات | 60 | BR2-ACC05-VOICE | BR2-VOICE-PC01, BR2-VOICE-PC02, BR2-VOICE-PC03, BR2-VOICE-PC04, BR2-VOICE-PC05, BR2-VOICE-PC06, BR2-VOICE-PC07 |
| BR2 | تقنية المعلومات | 99 | BR2-ACC06-IT | BR2-PHONE-IT, BR2-IT-PC01, BR2-IT-PC02, BR2-IT-PC03, BR2-IT-PC04, BR2-IT-PC05, BR2-IT-PC06, BR2-IT-PC07 |

## أوامر عمل محاكاة — ليست أعمالًا منجزة لعملاء
- فتح طلب تغيير للعميل A دون لمس العميل B
- اختبار منع الاتصال بين العميلين وتسليم سجل الصلاحيات

لكل طلب: دوّن طالب الخدمة والقسم والأثر والموافقة والإعداد السابق والتغيير والاختبار الإيجابي والسلبي وخط الرجوع ودليل التسليم. لا تضع بيانات موظفين حقيقيين.
