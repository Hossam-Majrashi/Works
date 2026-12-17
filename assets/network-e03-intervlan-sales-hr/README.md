# 03 — ربط أقسام المبيعات والموارد البشرية — Router-on-a-Stick

راوتر وسويتش وعشرة أجهزة طرفية (ثمانية حواسيب وطابعتان) موزعة بين VLAN 10 (المبيعات) وVLAN 20 (الموارد البشرية)، مع توجيه Inter-VLAN عبر وصلة Trunk على ether15.

## متطلبات التشغيل

- GNS3 GUI وServer بإصدار متوافق مع 2.2.61، وQEMU وVPCS وuBridge.
- صورة MikroTik CHR 7.20.4 في `~/GNS3/images/QEMU/`; شغّل `prepare-image.py` إن لم تكن موجودة.
- 2 جهاز CHR بذاكرة 256 MiB لكل جهاز (0.5 GiB إجمالًا) و10 جهاز VPCS.

## الفتح والتطبيق

- استخرج الحزمة، ثم شغّل `python3 prepare-project.py --destination ~/GNS3/projects/enterprise-labs-v3/e03-intervlan-sales-hr`.
- افتح `e03-intervlan-sales-hr.gns3` في GNS3، وابدأ أجهزة CHR أولًا، وعرّف `LabPassword` (16+ حرفًا) ثم طبّق ملف `.rsc` لكل جهاز عبر Console مرة واحدة.
- شغّل أجهزة VPCS؛ للأجهزة المضبوطة على DHCP نفّذ `ip dhcp` ثم `save` إذا لزم.

```routeros
:global LabPassword "YOUR_OWN_16_PLUS_CHARACTER_PASSWORD"
```

## خطة الربط

```text
R1 ether1 <-> SW1 ether15 | 802.1Q trunk VLAN 10,20
SW1 ether1 <-> PC1 eth0 | Access VLAN 10
SW1 ether2 <-> PC2 eth0 | Access VLAN 10
SW1 ether3 <-> PC3 eth0 | Access VLAN 10
SW1 ether4 <-> PC4 eth0 | Access VLAN 10
SW1 ether5 <-> Printer-Sales eth0 | Access VLAN 10
SW1 ether6 <-> PC5 eth0 | Access VLAN 20
SW1 ether7 <-> PC6 eth0 | Access VLAN 20
SW1 ether8 <-> PC7 eth0 | Access VLAN 20
SW1 ether9 <-> PC8 eth0 | Access VLAN 20
SW1 ether10 <-> Printer-HR eth0 | Access VLAN 20
```

## ملاحظات التنفيذ

- هذا مشروع GNS3 حقيقي بأجهزة وروابط فعلية، أُعيد بناؤه من مشروعي الأصلي في Packet Tracer (شرح2/Project 2.pkt + شرح2/VLAN.txt).
- الأجهزة الشبكية تعمل بـ MikroTik CHR (RouterOS 7.20.4) والحواسيب بـ VPCS دون استخدام أي صور أو أوامر Cisco في التشغيل.
- أوامر التشغيل النظيفة مفصولة في configs/؛ عرّف LabPassword محليًا قبل لصق ملفات .rsc عبر Serial Console.
- محاكاة IPv4 معزولة منقولة من تصميمي في Packet Tracer إلى GNS3 (RouterOS 7 / VPCS). لا اتصال بالإنترنت الحقيقي. اختبرها على نسخة خاصة بعد تشغيل CHR وتطبيق الإعدادات.
