# مراجع وقرارات التصميم

هذه نماذج أعمال مركبة من مبادئ ومناقشات علنية، وليست نسخًا معتمدة لشبكات الشركات المذكورة في المنتديات.

### MikroTik forum — Help on designing Mikrotik network
- النوع: تجربة مجتمع
- الرابط: https://forum.mikrotik.com/t/help-on-designing-mikrotik-network/153462
- ما أُخذ منه: مبنى ثلاثة طوابق ومكاتب مستأجرة؛ ضرورة منع الوصول المتبادل مع امتداد VLAN عبر السويتشات.

### MikroTik forum — Implementing a VLAN solution
- النوع: تجربة مجتمع
- الرابط: https://forum.mikrotik.com/t/implementing-a-vlan-solution/267203
- ما أُخذ منه: كاتب النقاش يصف مكتبًا وموقع إنتاج ووصلة ألياف؛ أهم اقتراح: حصر الأجهزة وبناء مصفوفة اتصال قبل تكثير VLANs.

### MikroTik — Bridge VLAN Table
- النوع: توثيق الشركة المصنّعة
- الرابط: https://help.mikrotik.com/docs/spaces/ROS/pages/28606465/Bridge+VLAN+Table
- ما أُخذ منه: Tagged/Untagged وPVID وCPU port وIngress filtering، لا مجرد إنشاء VLAN IDs.

### Ubuntu Server — Samba file server
- النوع: توثيق التوزيعة
- الرابط: https://documentation.ubuntu.com/server/how-to/samba/file-server/
- ما أُخذ منه: مشاركة ملفات فعلية؛ مثال المصدر يسمح بالضيف، لكن مشروعنا يستخدم مستخدمًا ومصادقة ولا ينسخ guest ok=yes.

### OpenPrinting CUPS — network printing and policies
- النوع: توثيق المشروع
- الرابط: https://openprinting.github.io/cups/doc/network.html
- ما أُخذ منه: IPP على TCP/631 وطابور طباعة مضبوط؛ ملف الإخراج يختبر قبول مهمة لا الورق أو تعريف طابعة فعلية.

### Asterisk — res_pjsip configuration examples
- النوع: توثيق المشروع
- الرابط: https://docs.asterisk.org/Configuration/Channel-Drivers/SIP/Configuring-res_pjsip/res_pjsip-Configuration-Examples/
- ما أُخذ منه: Endpoints وAuth وAOR وIdentify؛ لا نفترض أن Ping يثبت مكالمة أو صوتًا ثنائي الاتجاه.