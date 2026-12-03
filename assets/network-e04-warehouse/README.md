# شركة توزيع: مكتب ومخزن وشبكة جرد / Distribution office and warehouse

## الصفة وحالة التحقق
نموذج محاكاة لشبكة شركة مبني على مراجع علنية؛ ليس عملًا منفذًا لعميل ولا نسخة مصدّقة لشبكة منشأة بعينها. **القبول الشامل لهذه المجموعة غير مكتمل.** الفحوص الوظيفية الأساسية، إن وُجد سجل مطابق للمصدر الحالي، مذكورة في `verification.json` ولا تثبت بقية الاختبارات أو الاعتماد الأمني. لا تُنقل نتائج المختبرات القديمة إلى هذه التصاميم. الصورة shot1.png لقطة فعلية من GNS3 لأجهزة متوقفة؛ لا تثبت وحدها المرور أو نجاح الخدمات.

## احتياج العمل
ماسحات جرد بالمخزن تحتاج خدمة المخزون فقط، مع ملفات للحسابات وتجميع سجلات الشبكة في المقر.

## ما يميز هذا المشروع
مراقبة Linux فعلية بـPrometheus، Syslog مركزي، وفصل أجهزة الجرد وملحقات الموقع. هواتف موزعة داخل أقسام المكتب وطابعتان على الأقل وكاميرات مداخل وممرات بكل موقع، مع NVR تجريبي في المقر.

## المسار والأدوار
`LAB-ISP → SITE-EDGE → SITE-FW → SITE-CORE → SITE-ACC → endpoints / servers`
- EDGE جهاز مستقل: راوتر تسليم المزوّد، مسار افتراضي ومسار إلى Firewall. ليس جدارًا وهميًا بجوار الراوتر نفسه.
- Firewall: MikroTik CHR / RouterOS 7.20.4، State tracking وNAT وسياسة IPv4 بين المناطق. ليس NGFW أو IPS.
- Core: تحويل Layer 2؛ بوابات VLAN على Firewall لضمان مرور الاتصال الموجّه عبر السياسة.
- Access: منافذ مستخدمين Untagged + Uplink Tagged؛ 16 مضيفًا كحد أقصى لكل سويتش. سويتشات CHR تحاكي Bridge برمجيًا، لا ASIC أو PoE.
- Linux: Ubuntu 24.04 QEMU، خدمات فعلية حسب الدور؛ تثبّت الحزم مرة في صورة أساس ثم تعمل الأدوار دون تنزيل وقت تشغيل الشبكة المعزولة.
- VPCS نقاط اختبار IP؛ ليست حواسيب Windows أو هواتف أو كاميرات فعلية.

**88 جهازًا شاملًا جميع الأنواع**: 30 CHR، 25 Linux، والباقي VPCS. لا Cisco.

| الموقع | نقاط VPCS | سويتشات Access | WAN تجريبي للجدار |
|---|---:|---:|---|
| HQ | 22 | 14 | 203.0.113.6 |
| BR1 | 11 | 8 | 203.0.113.10 |

## الموارد
RAM المخصص للآلات ≈ 26.0 GiB، وتقدير أولي للمضيف ≥ 37 GiB مع هامش؛ ليس ضمان أداء أو قياسًا. شغّل مشروعًا واحدًا، ويمكنك تشغيل عينة أجهزة المستخدمين أولًا. صورة Ubuntu الأساسية 12 GiB افتراضيًا مع Linked clones؛ مساحة القرص الفعلية تنمو. CHR المجاني محدود إلى 1 Mbps upload لكل واجهة؛ لا نتائج Throughput أو MOS إنتاجية.

## تهيئة الصور ونسخة العمل الخاصة
المتطلبات: GNS3 2.2.x، QEMU، qemu-img، VPCS، openssl وgenisoimage أو xorriso، Python 3.11+ واتصال لتنزيل الصور وبناء صورة الأساس. لا حاجة لتعديل مصدر GNS3 الموجود عندك.
```bash
python3 prepare-chr.py
python3 prepare-project.py --base-only
python3 prepare-project.py
```
- صورة CHR من المورد وفق رخصته، وصورة Ubuntu الرسمية مع تحقق SHA256SUMS عبر HTTPS؛ لا نعيد توزيع أقراص المورد.
- بناء Ubuntu يستخدم QEMU user-mode NAT فقط لتنزيل الحزم، وليس ربطًا بشبكة شركتك. إصدار الحزم يتغير مع مستودعات Ubuntu؛ سجل البناء المحلي يحفظ checksum وقائمة الحزم، والنسخ الدقيقة داخل الآلة في `/var/lib/cv-base-packages.txt`.
- النسخة الجديدة تحفظ افتراضيًا في `~/GNS3/projects/enterprise-labs-v3/e04-warehouse`. يمنع السكربت الكتابة في assets أو فوق مجلد موجود. المشاريع السابقة لا تُحذف.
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
الجرد يعمل والملفات تتوقف: افحص TCP/443 مقابل TCP/445 بدل إعادة تشغيل الشبكة كلها.

## الحدود والفجوات قبل الإنتاج
الماسحات وCCTV نقاط IP اختبارية؛ الطباعة CUPS إلى ملف؛ لا باركود أو بث كاميرات أو WMS تجاري مثبت. الطباعة خدمة CUPS إلى ملف وليست طابعة ورقية؛ الهاتف عميل SIPp برتوكولي وليس جهازًا ماديًا. نقاط VPCS تمثل اتصال الحواسيب فقط. الكاميرات تبث إطارات JPEG اصطناعية عبر HTTP/MJPEG؛ NVR يجمع صورًا ثابتة، لا RTSP/ONVIF أو تسجيل فيديو أمني معتمد أو PoE.

مراجعة مستقلة قبل الإنتاج تشمل: capacity sizing، توافق التطبيقات، DHCP snooping/802.1X إن دُعما، نسخ احتياطي خارج الموقع ومشفّر، مراقبة وتنبيه فعلي، جرد منافذ وأصول، شهادات TLS موثوقة، تحديثات، حسابات فردية وRBAC، IPv6 مصمم بدل تعطيله، حماية طبقة ثانية، اعتماد HA والطاقة وإجراءات السلامة عند الحاجة. انظر `RUNBOOK.md`.

## ملفات التسليم
- `e04-warehouse.gns3`: الأجهزة والروابط الفعلية، لا تشغيل تلقائي شامل.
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
| `HQ-LABEL-PRINTER` | `LABEL-PRINTER` | الطباعة | 56 | `10.1.56.11` | — |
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

الكاميرات تبث JPEG/MJPEG اصطناعيًا على TCP/8080؛ جامع NVR في `10.1.57.20:8081` يسحب صورًا ثابتة. يسمح NVR إلى الكاميرات وIT إلى الإدارة، ويمنع خروج CCTV العام. حماية الخادم تمنع الوصول غير المخول داخل VLAN نفسها. لا تصوير أشخاص أو PoE أو RTSP/ONVIF أو ضمان تسجيل فيديو أمني.


## أقسام الشركة وحصر الأجهزة

| الموقع | القسم | VLAN | Access | الأجهزة |
|---|---|---|---|---|
| HQ | المبيعات والتشغيل | 10 | HQ-ACC01-SALES | HQ-PHONE-SALES, HQ-SALES-PC01, HQ-SALES-PC02 |
| HQ | المالية | 20 | HQ-ACC02-FINANCE | HQ-PHONE-FINANCE, HQ-PRINTER, HQ-FINANCE-PC01, HQ-FINANCE-PC02 |
| HQ | المحاسبة | 21 | HQ-ACC03-ACCOUNTING | HQ-PHONE-ACCT, HQ-ACCOUNTING-PC01, HQ-ACCOUNTING-PC02 |
| HQ | الموارد البشرية | 22 | HQ-ACC04-HR | HQ-PHONE-HR, HQ-PRINTER-HR, HQ-HR-PC01, HQ-HR-PC02 |
| HQ | الإدارة التنفيذية | 23 | HQ-ACC05-EXECUTIVE | HQ-PHONE-EXEC, HQ-EXECUTIVE-PC01, HQ-EXECUTIVE-PC02 |
| HQ | خدمة العملاء | 24 | HQ-ACC06-CUSTOMER-SERVICE | HQ-SIP-PHONE, HQ-CUSTOMER-SERVICE-PC01, HQ-CUSTOMER-SERVICE-PC02 |
| HQ | الضيوف | 30 | HQ-ACC07-GUEST | HQ-GUEST-PC01, HQ-GUEST-PC02 |
| HQ | الخوادم الداخلية | 40 | HQ-ACC08-SERVERS | HQ-INFRA, HQ-APP |
| HQ | البيع والجرد | 50 | HQ-ACC09-POS-INVENTORY | HQ-POS-INVENTORY-PC01, HQ-POS-INVENTORY-PC02 |
| HQ | مرافق الموقع | 55 | HQ-ACC10-FACILITIES | HQ-FACILITIES-PC01, HQ-FACILITIES-PC02 |
| HQ | الطباعة | 56 | HQ-ACC11-PRINT | HQ-LABEL-PRINTER |
| HQ | الأمن والكاميرات التمثيلية | 57 | HQ-ACC12-CCTV | HQ-CAMERA-ENTRY, HQ-NVR, HQ-CAMERA-HALL |
| HQ | الاتصالات | 60 | HQ-ACC13-VOICE | HQ-VOICE-PC01, HQ-VOICE-PC02, HQ-PBX |
| HQ | تقنية المعلومات | 99 | HQ-ACC14-IT | HQ-PHONE-IT, HQ-IT-PC01, HQ-IT-PC02, HQ-OPS, HQ-NMS |
| BR1 | المبيعات والتشغيل | 10 | BR1-ACC01-SALES | BR1-PHONE-SALES, BR1-PRINTER, BR1-SALES-PC01, BR1-SALES-PC02 |
| BR1 | خدمة العملاء | 24 | BR1-ACC02-CUSTOMER-SERVICE | BR1-SIP-PHONE, BR1-PRINTER-OFFICE, BR1-CUSTOMER-SERVICE-PC01, BR1-CUSTOMER-SERVICE-PC02 |
| BR1 | الضيوف | 30 | BR1-ACC03-GUEST | BR1-GUEST-PC01, BR1-GUEST-PC02 |
| BR1 | البيع والجرد | 50 | BR1-ACC04-POS-INVENTORY | BR1-POS-INVENTORY-PC01, BR1-POS-INVENTORY-PC02 |
| BR1 | مرافق الموقع | 55 | BR1-ACC05-FACILITIES | BR1-FACILITIES-PC01 |
| BR1 | الأمن والكاميرات التمثيلية | 57 | BR1-ACC06-CCTV | BR1-CAMERA-ENTRY, BR1-CAMERA-HALL |
| BR1 | الاتصالات | 60 | BR1-ACC07-VOICE | BR1-VOICE-PC01 |
| BR1 | تقنية المعلومات | 99 | BR1-ACC08-IT | BR1-PHONE-IT, BR1-IT-PC01 |

## أوامر عمل محاكاة — ليست أعمالًا منجزة لعملاء
- إضافة جهاز جرد وطابعة ملصقات في منطقة التشغيل
- معالجة تعطل الجرد مع إبقاء صلاحيات المالية مستقلة

لكل طلب: دوّن طالب الخدمة والقسم والأثر والموافقة والإعداد السابق والتغيير والاختبار الإيجابي والسلبي وخط الرجوع ودليل التسليم. لا تضع بيانات موظفين حقيقيين.
