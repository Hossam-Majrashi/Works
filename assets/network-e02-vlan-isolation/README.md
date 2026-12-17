# 02 — عزل شبكات الطلاب والإدارة — Layer 2 VLANs

سويتش طبقة ثانية مع أربعة حواسيب مقسمة إلى VLAN 10 (الطلاب) وVLAN 20 (الإدارة) دون راوتر؛ يتواصل أجهزة كل قسم داخليًا ويفشل الاتصال بين القسمين.

## متطلبات التشغيل

- GNS3 GUI وServer بإصدار متوافق مع 2.2.61، وQEMU وVPCS وuBridge.
- صورة MikroTik CHR 7.20.4 في `~/GNS3/images/QEMU/`; شغّل `prepare-image.py` إن لم تكن موجودة.
- 1 جهاز CHR بذاكرة 256 MiB لكل جهاز (0.25 GiB إجمالًا) و4 جهاز VPCS.

## الفتح والتطبيق

- استخرج الحزمة، ثم شغّل `python3 prepare-project.py --destination ~/GNS3/projects/enterprise-labs-v3/e02-vlan-isolation`.
- افتح `e02-vlan-isolation.gns3` في GNS3، وابدأ أجهزة CHR أولًا، وعرّف `LabPassword` (16+ حرفًا) ثم طبّق ملف `.rsc` لكل جهاز عبر Console مرة واحدة.
- شغّل أجهزة VPCS؛ للأجهزة المضبوطة على DHCP نفّذ `ip dhcp` ثم `save` إذا لزم.

```routeros
:global LabPassword "YOUR_OWN_16_PLUS_CHARACTER_PASSWORD"
```

## خطة الربط

```text
SW1 ether1 <-> PC1 eth0 | Access VLAN 10
SW1 ether2 <-> PC2 eth0 | Access VLAN 10
SW1 ether3 <-> PC4 eth0 | Access VLAN 20
SW1 ether4 <-> PC3 eth0 | Access VLAN 20
```

## ملاحظات التنفيذ

- هذا مشروع GNS3 حقيقي بأجهزة وروابط فعلية، أُعيد بناؤه من مشروعي الأصلي في Packet Tracer (3/Students-Admin-vlan10-vlan20.pkt + 3/commands.txt).
- الأجهزة الشبكية تعمل بـ MikroTik CHR (RouterOS 7.20.4) والحواسيب بـ VPCS دون استخدام أي صور أو أوامر Cisco في التشغيل.
- أوامر التشغيل النظيفة مفصولة في configs/؛ عرّف LabPassword محليًا قبل لصق ملفات .rsc عبر Serial Console.
- محاكاة IPv4 معزولة منقولة من تصميمي في Packet Tracer إلى GNS3 (RouterOS 7 / VPCS). لا اتصال بالإنترنت الحقيقي. اختبرها على نسخة خاصة بعد تشغيل CHR وتطبيق الإعدادات.
