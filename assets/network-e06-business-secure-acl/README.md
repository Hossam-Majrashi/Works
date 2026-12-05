# 06 — تصميم شبكة أعمال آمنة — VLANs وDHCP وسياسة ACL

شبكة شركة بثلاثة أقسام (HR وSales وIT) عبر VLANs 10 و20 و30، مع خادم DHCP لكل قسم على R1، وقواعد جدار ناري تمنع HR من الوصول إلى IT بينما يملك IT صلاحية كاملة.

## متطلبات التشغيل

- GNS3 GUI وServer بإصدار متوافق مع 2.2.61، وQEMU وVPCS وuBridge.
- صورة MikroTik CHR 7.20.4 في `~/GNS3/images/QEMU/`; شغّل `prepare-image.py` إن لم تكن موجودة.
- 2 جهاز CHR بذاكرة 256 MiB لكل جهاز (0.5 GiB إجمالًا) و9 جهاز VPCS.

## الفتح والتطبيق

- استخرج الحزمة، ثم شغّل `python3 prepare-project.py --destination ~/GNS3/projects/enterprise-labs-v3/e06-business-secure-acl`.
- افتح `e06-business-secure-acl.gns3` في GNS3، وابدأ أجهزة CHR أولًا، وعرّف `LabPassword` (16+ حرفًا) ثم طبّق ملف `.rsc` لكل جهاز عبر Console مرة واحدة.
- شغّل أجهزة VPCS؛ للأجهزة المضبوطة على DHCP نفّذ `ip dhcp` ثم `save` إذا لزم.

```routeros
:global LabPassword "YOUR_OWN_16_PLUS_CHARACTER_PASSWORD"
```

## خطة الربط

```text
R1 ether1 <-> SW1 ether24 | 802.1Q trunk VLAN 10,20,30
SW1 ether1 <-> HR-PC1 eth0 | Access VLAN 10
SW1 ether2 <-> HR-PC2 eth0 | Access VLAN 10
SW1 ether3 <-> HR-PC3 eth0 | Access VLAN 10
SW1 ether4 <-> SALES-PC1 eth0 | Access VLAN 20
SW1 ether5 <-> SALES-PC2 eth0 | Access VLAN 20
SW1 ether6 <-> SALES-PC3 eth0 | Access VLAN 20
SW1 ether7 <-> IT-PC1 eth0 | Access VLAN 30
SW1 ether8 <-> IT-PC2 eth0 | Access VLAN 30
SW1 ether9 <-> IT-PC3 eth0 | Access VLAN 30
```

## ملاحظات التنفيذ

- هذا مشروع GNS3 حقيقي بأجهزة وروابط فعلية، أُعيد بناؤه من مشروعي الأصلي في Packet Tracer (Business Secure Network Design/1.pkt + Business Secure Network Design.txt).
- الأجهزة الشبكية تعمل بـ MikroTik CHR (RouterOS 7.20.4) والحواسيب بـ VPCS دون استخدام أي صور أو أوامر Cisco في التشغيل.
- أوامر التشغيل النظيفة مفصولة في configs/؛ عرّف LabPassword محليًا قبل لصق ملفات .rsc عبر Serial Console.
- محاكاة IPv4 معزولة منقولة من تصميمي في Packet Tracer إلى GNS3 (RouterOS 7 / VPCS). لا اتصال بالإنترنت الحقيقي. اختبرها على نسخة خاصة بعد تشغيل CHR وتطبيق الإعدادات.
