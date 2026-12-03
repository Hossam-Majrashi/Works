# مراجع وقرارات التصميم

هذه نماذج أعمال مركبة من مبادئ ومناقشات علنية، وليست نسخًا معتمدة لشبكات الشركات المذكورة في المنتديات.

### NIST SP 800-82 Rev.3 — OT security
- النوع: رسمي
- الرابط: https://csrc.nist.gov/pubs/sp/800/82/r3/final
- ما أُخذ منه: فصل IT/OT وتقييد الصيانة ومراعاة السلامة والتوافر. الخادم التجريبي لا يحاكي عملية صناعية أو PLC حقيقيًا.

### Network Engineering — industrial addressing discussion
- النوع: إجابات مجتمع
- الرابط: https://networkengineering.stackexchange.com/questions/63517
- ما أُخذ منه: عزل وحدات Modbus خلف بوابة وتجميع القراءة؛ تجنّب العناوين المكررة. ليس تدقيقًا لشبكة مصنع.

### MikroTik forum — Implementing a VLAN solution
- النوع: تجربة مجتمع
- الرابط: https://forum.mikrotik.com/t/implementing-a-vlan-solution/267203
- ما أُخذ منه: كاتب النقاش يصف مكتبًا وموقع إنتاج ووصلة ألياف؛ أهم اقتراح: حصر الأجهزة وبناء مصفوفة اتصال قبل تكثير VLANs.

### MikroTik — WireGuard
- النوع: توثيق الشركة المصنّعة
- الرابط: https://help.mikrotik.com/docs/spaces/ROS/pages/69664792/WireGuard
- ما أُخذ منه: المفتاح العام وAllowed addresses ومسارات العودة وقواعد input/forward؛ لا تنشر المفتاح الخاص.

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