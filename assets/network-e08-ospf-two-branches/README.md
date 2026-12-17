# 08 — شبكة فرعين بـ OSPF وخوادم DHCP وطابعات وهواتف

راوتران (R1 بـ Router-ID 1.1.1.1 وR2 بـ 2.2.2.2) مرتبطان عبر 10.0.0.0/30 بـ OSPF Area 0، مع سويتشين (192.168.10.3 و192.168.20.3) وخادمي DHCP مستقلين (192.168.10.2 و192.168.20.2) وعشرة حواسيب وطابعتين وهاتفين.

## متطلبات التشغيل

- GNS3 GUI وServer بإصدار متوافق مع 2.2.61، وQEMU وVPCS وuBridge.
- صورة MikroTik CHR 7.20.4 في `~/GNS3/images/QEMU/`; شغّل `prepare-image.py` إن لم تكن موجودة.
- 6 جهاز CHR بذاكرة 256 MiB لكل جهاز (1.5 GiB إجمالًا) و14 جهاز VPCS.

## الفتح والتطبيق

- استخرج الحزمة، ثم شغّل `python3 prepare-project.py --destination ~/GNS3/projects/enterprise-labs-v3/e08-ospf-two-branches`.
- افتح `e08-ospf-two-branches.gns3` في GNS3، وابدأ أجهزة CHR أولًا، وعرّف `LabPassword` (16+ حرفًا) ثم طبّق ملف `.rsc` لكل جهاز عبر Console مرة واحدة.
- شغّل أجهزة VPCS؛ للأجهزة المضبوطة على DHCP نفّذ `ip dhcp` ثم `save` إذا لزم.

```routeros
:global LabPassword "YOUR_OWN_16_PLUS_CHARACTER_PASSWORD"
```

## خطة الربط

```text
R1 ether2 <-> R2 ether2 | OSPF Area 0 transit 10.0.0.0/30
R1 ether1 <-> SW1 ether25 | Branch 1 LAN 192.168.10.1/24
R2 ether1 <-> SW2 ether25 | Branch 2 LAN 192.168.20.1/24
SW1 ether7 <-> DHCP-SRV1 ether1 | Branch 1 DHCP Server
SW2 ether7 <-> DHCP-SRV2 ether1 | Branch 2 DHCP Server
SW1 ether1 <-> PC1 eth0 | Branch 1 DHCP client
SW1 ether2 <-> PC2 eth0 | Branch 1 DHCP client
SW1 ether3 <-> PC3 eth0 | Branch 1 DHCP client
SW1 ether4 <-> PC4 eth0 | Branch 1 DHCP client
SW1 ether5 <-> PC5 eth0 | Branch 1 DHCP client
SW1 ether6 <-> Printer1 eth0 | Static Printer 1
SW1 ether8 <-> Phone1 eth0 | Branch 1 IP Phone
SW2 ether1 <-> PC6 eth0 | Branch 2 DHCP client
SW2 ether2 <-> PC7 eth0 | Branch 2 DHCP client
SW2 ether3 <-> PC8 eth0 | Branch 2 DHCP client
SW2 ether4 <-> PC9 eth0 | Branch 2 DHCP client
SW2 ether5 <-> PC10 eth0 | Branch 2 DHCP client
SW2 ether6 <-> Printer2 eth0 | Static Printer 2
SW2 ether8 <-> Phone2 eth0 | Branch 2 IP Phone
```

## ملاحظات التنفيذ

- هذا مشروع GNS3 حقيقي بأجهزة وروابط فعلية، أُعيد بناؤه من مشروعي الأصلي في Packet Tracer (OSPF/1.pkt + OSPF - 2/1.pkt + OSPF-test.txt).
- الأجهزة الشبكية تعمل بـ MikroTik CHR (RouterOS 7.20.4) والحواسيب بـ VPCS دون استخدام أي صور أو أوامر Cisco في التشغيل.
- أوامر التشغيل النظيفة مفصولة في configs/؛ عرّف LabPassword محليًا قبل لصق ملفات .rsc عبر Serial Console.
- محاكاة IPv4 معزولة منقولة من تصميمي في Packet Tracer إلى GNS3 (RouterOS 7 / VPCS). لا اتصال بالإنترنت الحقيقي. اختبرها على نسخة خاصة بعد تشغيل CHR وتطبيق الإعدادات.
