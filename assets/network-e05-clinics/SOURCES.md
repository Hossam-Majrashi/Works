# مراجع وقرارات التصميم

هذه نماذج أعمال مركبة من مبادئ ومناقشات علنية، وليست نسخًا معتمدة لشبكات الشركات المذكورة في المنتديات.

### NIST SP 800-66 Rev.2 — health information security
- النوع: رسمي
- الرابط: https://csrc.nist.gov/pubs/sp/800/66/r2/final
- ما أُخذ منه: حماية البيانات الصحية وإدارة المخاطر. الاسترشاد لا يعني امتثال HIPAA أو اعتماد منشأة صحية.

### NIST SP 800-41 Rev.1 — firewall policy
- النوع: رسمي
- الرابط: https://csrc.nist.gov/pubs/sp/800/41/r1/final
- ما أُخذ منه: سياسة مكتوبة، فصل مناطق الثقة، واختبار القواعد؛ مرجع مبادئ قديم لا وصفة منتجات حديثة.

### MikroTik — WireGuard
- النوع: توثيق الشركة المصنّعة
- الرابط: https://help.mikrotik.com/docs/spaces/ROS/pages/69664792/WireGuard
- ما أُخذ منه: المفتاح العام وAllowed addresses ومسارات العودة وقواعد input/forward؛ لا تنشر المفتاح الخاص.

### Prometheus — Node Exporter
- النوع: توثيق المشروع
- الرابط: https://prometheus.io/docs/guides/node-exporter/
- ما أُخذ منه: جمع مؤشرات Linux واختبار up؛ لا نسمّي مجرد Netwatch منصة مراقبة مركزية.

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