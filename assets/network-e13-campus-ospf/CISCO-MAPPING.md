# المقابلة بين تصميم المستخدم وتنفيذ GNS3

- المشروع أُعيد بناؤه من الصورة والأوامر، لا بتحويل ملف PKT أو تغيير امتداده. تتطابق البنية والعناوين وVLANs وOSPF، وتختلف المنصة وصياغة الأوامر.
- الراوتران R1 وR2 هما CHR/RouterOS 7. السويتشان S1 وS2 هما CHR يعملان كجسري L2 مع VLAN filtering، لا Ethernet switch عام بلا إعدادات.
- الحواسيب PC1–PC8 هي VPCS بعناوين ثابتة؛ لا حواسيب معاد تسميتها كهواتف أو معدات غير موجودة في الصورة.
- g0/1 على الراوتر يقابل ether1، وg0/0 يقابل ether2. fa0/1–24 على السويتش تقابل ether1–24، وg0/1 يقابل ether25، وg0/2 يقابل ether26.
- encapsulation dot1Q تقابل واجهات VLAN على ether1، وAccess VLAN تقابل PVID وجدول Bridge VLAN، وTrunk يقابله tagged ether25 على السويتش.
- router ospf يقابله OSPF instance وarea وinterface-template. تُستخدم passive على واجهات الأقسام مع إبقاء إعلان شبكاتها.
- لا enable أو line console أو line vty في RouterOS. لا ننسخ كلمات المرور القصيرة أو Telnet؛ الحماية عبر حساب admin محلي قوي، وتعطيل خدمات الإدارة الشبكية وConsole داخل المختبر.
- رسالة التحذير تقابل system note، وحفظ RouterOS تلقائي؛ VPCS يحتاج save. ليس مطلوبًا جهاز Cisco أو IOS أو Packet Tracer لهذه الحزمة.
