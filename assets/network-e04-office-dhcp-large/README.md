# 04 — شبكة مكتب موسعة — خادم DHCP مركزي

نسخة موسعة من شبكة المكتب تضم راوتر DHCP-Server، وسويتش بـ 26 منفذًا، وخادم Server1 بعنوان ثابت 192.168.1.10، و21 جهاز حاسوب تحصل على عناوينها تلقائيًا من نطاق OFFICE_PC.

## متطلبات التشغيل

- GNS3 GUI وServer بإصدار متوافق مع 2.2.61، وQEMU وVPCS وuBridge.
- صورة MikroTik CHR 7.20.4 في `~/GNS3/images/QEMU/`; شغّل `prepare-image.py` إن لم تكن موجودة.
- 2 جهاز CHR بذاكرة 256 MiB لكل جهاز (0.5 GiB إجمالًا) و22 جهاز VPCS.

## الفتح والتطبيق

- استخرج الحزمة، ثم شغّل `python3 prepare-project.py --destination ~/GNS3/projects/enterprise-labs-v3/e04-office-dhcp-large`.
- افتح `e04-office-dhcp-large.gns3` في GNS3، وابدأ أجهزة CHR أولًا، وعرّف `LabPassword` (16+ حرفًا) ثم طبّق ملف `.rsc` لكل جهاز عبر Console مرة واحدة.
- شغّل أجهزة VPCS؛ للأجهزة المضبوطة على DHCP نفّذ `ip dhcp` ثم `save` إذا لزم.

```routeros
:global LabPassword "YOUR_OWN_16_PLUS_CHARACTER_PASSWORD"
```

## خطة الربط

```text
DHCP-Server ether1 <-> SW1 ether25 | LAN gateway 192.168.1.1/24
SW1 ether1 <-> Server1 eth0 | Static server (.10)
SW1 ether2 <-> PC1 eth0 | DHCP client
SW1 ether3 <-> PC2 eth0 | DHCP client
SW1 ether4 <-> PC3 eth0 | DHCP client
SW1 ether5 <-> PC4 eth0 | DHCP client
SW1 ether6 <-> PC5 eth0 | DHCP client
SW1 ether7 <-> PC6 eth0 | DHCP client
SW1 ether8 <-> PC7 eth0 | DHCP client
SW1 ether9 <-> PC8 eth0 | DHCP client
SW1 ether10 <-> PC9 eth0 | DHCP client
SW1 ether11 <-> PC10 eth0 | DHCP client
SW1 ether12 <-> PC11 eth0 | DHCP client
SW1 ether13 <-> PC12 eth0 | DHCP client
SW1 ether14 <-> PC13 eth0 | DHCP client
SW1 ether15 <-> PC14 eth0 | DHCP client
SW1 ether16 <-> PC15 eth0 | DHCP client
SW1 ether17 <-> PC16 eth0 | DHCP client
SW1 ether18 <-> PC17 eth0 | DHCP client
SW1 ether19 <-> PC18 eth0 | DHCP client
SW1 ether20 <-> PC19 eth0 | DHCP client
SW1 ether21 <-> PC20 eth0 | DHCP client
SW1 ether22 <-> PC21 eth0 | DHCP client
```

## ملاحظات التنفيذ

- هذا مشروع GNS3 حقيقي بأجهزة وروابط فعلية، أُعيد بناؤه من مشروعي الأصلي في Packet Tracer (DHCP/Project Hossam Majrashi DHCP.pkt + DHCP/Project dtcp.txt).
- الأجهزة الشبكية تعمل بـ MikroTik CHR (RouterOS 7.20.4) والحواسيب بـ VPCS دون استخدام أي صور أو أوامر Cisco في التشغيل.
- أوامر التشغيل النظيفة مفصولة في configs/؛ عرّف LabPassword محليًا قبل لصق ملفات .rsc عبر Serial Console.
- محاكاة IPv4 معزولة منقولة من تصميمي في Packet Tracer إلى GNS3 (RouterOS 7 / VPCS). لا اتصال بالإنترنت الحقيقي. اختبرها على نسخة خاصة بعد تشغيل CHR وتطبيق الإعدادات.
