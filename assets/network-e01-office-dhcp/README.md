# 01 — شبكة مكتب وخدمة DHCP وطابعة ثابتة

راوتر R1 يوزع العناوين عبر DHCP لنطاق 192.168.1.0/24 مع استثناء 192.168.1.1–192.168.1.10 لحفظ عنوان الطابعة الثابت 192.168.1.5 وستة حواسيب متصلة بسويتش.

## متطلبات التشغيل

- GNS3 GUI وServer بإصدار متوافق مع 2.2.61، وQEMU وVPCS وuBridge.
- صورة MikroTik CHR 7.20.4 في `~/GNS3/images/QEMU/`; شغّل `prepare-image.py` إن لم تكن موجودة.
- 2 جهاز CHR بذاكرة 256 MiB لكل جهاز (0.5 GiB إجمالًا) و7 جهاز VPCS.

## الفتح والتطبيق

- استخرج الحزمة، ثم شغّل `python3 prepare-project.py --destination ~/GNS3/projects/enterprise-labs-v3/e01-office-dhcp`.
- افتح `e01-office-dhcp.gns3` في GNS3، وابدأ أجهزة CHR أولًا، وعرّف `LabPassword` (16+ حرفًا) ثم طبّق ملف `.rsc` لكل جهاز عبر Console مرة واحدة.
- شغّل أجهزة VPCS؛ للأجهزة المضبوطة على DHCP نفّذ `ip dhcp` ثم `save` إذا لزم.

```routeros
:global LabPassword "YOUR_OWN_16_PLUS_CHARACTER_PASSWORD"
```

## خطة الربط

```text
R1 ether1 <-> SW1 ether25 | LAN gateway 192.168.1.1/24
SW1 ether1 <-> PC1 eth0 | DHCP client
SW1 ether2 <-> PC2 eth0 | DHCP client
SW1 ether3 <-> PC3 eth0 | DHCP client
SW1 ether4 <-> PC4 eth0 | DHCP client
SW1 ether5 <-> PC5 eth0 | DHCP client
SW1 ether6 <-> PC6 eth0 | DHCP client
SW1 ether7 <-> Printer1 eth0 | Static printer (excluded .1-.10)
```

## ملاحظات التنفيذ

- هذا مشروع GNS3 حقيقي بأجهزة وروابط فعلية، أُعيد بناؤه من مشروعي الأصلي في Packet Tracer (1/first project.pkt + 1/command.txt).
- الأجهزة الشبكية تعمل بـ MikroTik CHR (RouterOS 7.20.4) والحواسيب بـ VPCS دون استخدام أي صور أو أوامر Cisco في التشغيل.
- أوامر التشغيل النظيفة مفصولة في configs/؛ عرّف LabPassword محليًا قبل لصق ملفات .rsc عبر Serial Console.
- محاكاة IPv4 معزولة منقولة من تصميمي في Packet Tracer إلى GNS3 (RouterOS 7 / VPCS). لا اتصال بالإنترنت الحقيقي. اختبرها على نسخة خاصة بعد تشغيل CHR وتطبيق الإعدادات.
