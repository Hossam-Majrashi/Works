# 05 — ربط شبكتين محليتين عبر راوتر واحد

راوتر واحد يربط شبكتين منفصلتين (192.168.10.0/24 و192.168.1.0/24) عبر سويتشين، تضم كل شبكة أربعة حواسيب وطابعة، مع البوابات 192.168.10.5 و192.168.1.5 كما في التصميم الأصلي.

## متطلبات التشغيل

- GNS3 GUI وServer بإصدار متوافق مع 2.2.61، وQEMU وVPCS وuBridge.
- صورة MikroTik CHR 7.20.4 في `~/GNS3/images/QEMU/`; شغّل `prepare-image.py` إن لم تكن موجودة.
- 3 جهاز CHR بذاكرة 256 MiB لكل جهاز (0.75 GiB إجمالًا) و10 جهاز VPCS.

## الفتح والتطبيق

- استخرج الحزمة، ثم شغّل `python3 prepare-project.py --destination ~/GNS3/projects/enterprise-labs-v3/e05-two-network-routing`.
- افتح `e05-two-network-routing.gns3` في GNS3، وابدأ أجهزة CHR أولًا، وعرّف `LabPassword` (16+ حرفًا) ثم طبّق ملف `.rsc` لكل جهاز عبر Console مرة واحدة.
- شغّل أجهزة VPCS؛ للأجهزة المضبوطة على DHCP نفّذ `ip dhcp` ثم `save` إذا لزم.

```routeros
:global LabPassword "YOUR_OWN_16_PLUS_CHARACTER_PASSWORD"
```

## خطة الربط

```text
SW1 ether24 <-> R1 ether1 | LAN A 192.168.10.5/24
SW2 ether24 <-> R1 ether2 | LAN B 192.168.1.5/24
SW1 ether1 <-> PC1 eth0 | LAN A 192.168.10.0/24
SW1 ether2 <-> PC2 eth0 | LAN A 192.168.10.0/24
SW1 ether3 <-> PC3 eth0 | LAN A 192.168.10.0/24
SW1 ether4 <-> PC4 eth0 | LAN A 192.168.10.0/24
SW1 ether6 <-> Printer1 eth0 | LAN A 192.168.10.0/24
SW2 ether1 <-> PC5 eth0 | LAN B 192.168.1.0/24
SW2 ether2 <-> PC6 eth0 | LAN B 192.168.1.0/24
SW2 ether3 <-> PC7 eth0 | LAN B 192.168.1.0/24
SW2 ether4 <-> PC8 eth0 | LAN B 192.168.1.0/24
SW2 ether6 <-> Printer2 eth0 | LAN B 192.168.1.0/24
```

## ملاحظات التنفيذ

- هذا مشروع GNS3 حقيقي بأجهزة وروابط فعلية، أُعيد بناؤه من مشروعي الأصلي في Packet Tracer (Two-Network Connectivity Project/1.pkt).
- الأجهزة الشبكية تعمل بـ MikroTik CHR (RouterOS 7.20.4) والحواسيب بـ VPCS دون استخدام أي صور أو أوامر Cisco في التشغيل.
- أوامر التشغيل النظيفة مفصولة في configs/؛ عرّف LabPassword محليًا قبل لصق ملفات .rsc عبر Serial Console.
- محاكاة IPv4 معزولة منقولة من تصميمي في Packet Tracer إلى GNS3 (RouterOS 7 / VPCS). لا اتصال بالإنترنت الحقيقي. اختبرها على نسخة خاصة بعد تشغيل CHR وتطبيق الإعدادات.
