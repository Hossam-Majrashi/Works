# 07 — توجيه ديناميكي بين شبكتين — OSPFv2 Area 0

راوتران R1 وR2 متصلان عبر شبكة 192.168.12.0/24 ببروتوكول OSPFv2 Area 0، مع شبكتين محليتين (192.168.1.0/24 و192.168.2.0/24) تضم كل منهما 4 حواسيب وطابعة.

## متطلبات التشغيل

- GNS3 GUI وServer بإصدار متوافق مع 2.2.61، وQEMU وVPCS وuBridge.
- صورة MikroTik CHR 7.20.4 في `~/GNS3/images/QEMU/`; شغّل `prepare-image.py` إن لم تكن موجودة.
- 4 جهاز CHR بذاكرة 256 MiB لكل جهاز (1.0 GiB إجمالًا) و10 جهاز VPCS.

## الفتح والتطبيق

- استخرج الحزمة، ثم شغّل `python3 prepare-project.py --destination ~/GNS3/projects/enterprise-labs-v3/e07-ospf-two-routers`.
- افتح `e07-ospf-two-routers.gns3` في GNS3، وابدأ أجهزة CHR أولًا، وعرّف `LabPassword` (16+ حرفًا) ثم طبّق ملف `.rsc` لكل جهاز عبر Console مرة واحدة.
- شغّل أجهزة VPCS؛ للأجهزة المضبوطة على DHCP نفّذ `ip dhcp` ثم `save` إذا لزم.

```routeros
:global LabPassword "YOUR_OWN_16_PLUS_CHARACTER_PASSWORD"
```

## خطة الربط

```text
R1 ether1 <-> R2 ether1 | OSPF Area 0 transit 192.168.12.0/24
R1 ether2 <-> SW1 ether3 | LAN1 192.168.1.1/24
R2 ether2 <-> SW2 ether3 | LAN2 192.168.2.1/24
SW1 ether1 <-> PC1 eth0 | LAN 192.168.1.0/24
SW1 ether2 <-> PC2 eth0 | LAN 192.168.1.0/24
SW1 ether4 <-> PC3 eth0 | LAN 192.168.1.0/24
SW1 ether5 <-> PC4 eth0 | LAN 192.168.1.0/24
SW1 ether6 <-> Printer1 eth0 | LAN 192.168.1.0/24
SW2 ether1 <-> PC5 eth0 | LAN 192.168.2.0/24
SW2 ether2 <-> PC6 eth0 | LAN 192.168.2.0/24
SW2 ether4 <-> PC7 eth0 | LAN 192.168.2.0/24
SW2 ether5 <-> PC8 eth0 | LAN 192.168.2.0/24
SW2 ether6 <-> Printer2 eth0 | LAN 192.168.2.0/24
```

## ملاحظات التنفيذ

- هذا مشروع GNS3 حقيقي بأجهزة وروابط فعلية، أُعيد بناؤه من مشروعي الأصلي في Packet Tracer (OSPF-3/1.pkt + OSPF-3/New Text Document.txt).
- الأجهزة الشبكية تعمل بـ MikroTik CHR (RouterOS 7.20.4) والحواسيب بـ VPCS دون استخدام أي صور أو أوامر Cisco في التشغيل.
- أوامر التشغيل النظيفة مفصولة في configs/؛ عرّف LabPassword محليًا قبل لصق ملفات .rsc عبر Serial Console.
- محاكاة IPv4 معزولة منقولة من تصميمي في Packet Tracer إلى GNS3 (RouterOS 7 / VPCS). لا اتصال بالإنترنت الحقيقي. اختبرها على نسخة خاصة بعد تشغيل CHR وتطبيق الإعدادات.
