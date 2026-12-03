# مراجع وقرارات التصميم

هذه نماذج أعمال مركبة من مبادئ ومناقشات علنية، وليست نسخًا معتمدة لشبكات الشركات المذكورة في المنتديات.

### OPNsense — Guest network
- النوع: توثيق مصنّع
- الرابط: https://docs.opnsense.org/manual/how-tos/guestnet.html
- ما أُخذ منه: فصل الضيوف عن الإدارة والموارد الداخلية؛ مرجع تصميم وليس صيغة أوامر RouterOS.

### MikroTik — HotSpot captive portal
- النوع: توثيق الشركة المصنّعة
- الرابط: https://help.mikrotik.com/docs/spaces/ROS/pages/56459266/HotSpot+-+Captive+portal
- ما أُخذ منه: HotSpot ميزة مستقلة عن VLAN وعن تغطية Wi-Fi. تفعيلها اختياري بعد اختبار العزل، وليس شهادة جاهزية بوابة فندق.

### MikroTik — Bridge VLAN Table
- النوع: توثيق الشركة المصنّعة
- الرابط: https://help.mikrotik.com/docs/spaces/ROS/pages/28606465/Bridge+VLAN+Table
- ما أُخذ منه: Tagged/Untagged وPVID وCPU port وIngress filtering، لا مجرد إنشاء VLAN IDs.

### NIST SP 800-41 Rev.1 — firewall policy
- النوع: رسمي
- الرابط: https://csrc.nist.gov/pubs/sp/800/41/r1/final
- ما أُخذ منه: سياسة مكتوبة، فصل مناطق الثقة، واختبار القواعد؛ مرجع مبادئ قديم لا وصفة منتجات حديثة.

### OpenPrinting CUPS — network printing and policies
- النوع: توثيق المشروع
- الرابط: https://openprinting.github.io/cups/doc/network.html
- ما أُخذ منه: IPP على TCP/631 وطابور طباعة مضبوط؛ ملف الإخراج يختبر قبول مهمة لا الورق أو تعريف طابعة فعلية.

### Asterisk — res_pjsip configuration examples
- النوع: توثيق المشروع
- الرابط: https://docs.asterisk.org/Configuration/Channel-Drivers/SIP/Configuring-res_pjsip/res_pjsip-Configuration-Examples/
- ما أُخذ منه: Endpoints وAuth وAOR وIdentify؛ لا نفترض أن Ping يثبت مكالمة أو صوتًا ثنائي الاتجاه.

### Ubuntu Server — Samba file server
- النوع: توثيق التوزيعة
- الرابط: https://documentation.ubuntu.com/server/how-to/samba/file-server/
- ما أُخذ منه: مشاركة ملفات فعلية؛ مثال المصدر يسمح بالضيف، لكن مشروعنا يستخدم مستخدمًا ومصادقة ولا ينسخ guest ok=yes.