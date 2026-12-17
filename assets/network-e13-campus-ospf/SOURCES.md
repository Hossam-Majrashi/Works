# مصادر إعادة بناء الشبكة وحدود الأدلة

## خطة مقابلة تصميم المستخدم مع GNS3

توثيق إعادة بناء من متطلبات المستخدم

استُخدمت لإعادة بناء التصميم والربط والعناوين داخل GNS3؛ ملف PKT والصورة القديمة محفوظان خصوصيًا ولا يُقدمان كدليل تشغيل GNS3.

`CISCO-MAPPING.md`

## MikroTik — OSPF

مرجع رسمي للإحالة

صياغة RouterOS 7 تستخدم instance وarea وinterface-template؛ يُفصل المصدر التنفيذي عن صياغة IOS. الرابط للإحالة؛ التشغيل المسجل هو دليل دعم الأوامر محليًا.

https://help.mikrotik.com/docs/spaces/ROS/pages/328206/OSPF

## MikroTik — Bridge VLAN Table

مرجع رسمي

ضبط tagged وuntagged وPVID ثم تفعيل VLAN filtering. لا نساوي الفصل المنطقي بمنع الاتصال الموجّه.

https://help.mikrotik.com/docs/spaces/ROS/pages/28606465/Bridge+VLAN+Table

## MikroTik — Cloud Hosted Router

مرجع رسمي

صورة CHR تُجهّز خارج الموقع؛ لا نوزع صورة المورد. حد الرخصة المجانية لا يسمح باستنتاج أداء شبكة فعلية من Ping.

https://help.mikrotik.com/docs/spaces/ROS/pages/18350234/Cloud+Hosted+Router+CHR

- الصورة الأصلية وملف Packet Tracer محفوظان خصوصيًا للمقارنة فقط؛ الصورة المنشورة الحالية يجب أن تكون من GNS3 أو مخططًا موسومًا بوضوح حتى تتوفر لقطة فعلية.
- أدلة هذه النسخة مرتبطة ببصمة المصدر الحالي فقط؛ لا تُنقل فحوص مشاريع 1–12 أو أي لقطة Packet Tracer إلى هذا المشروع.
- full passed يبقى false: لا اعتماد إنتاجي أو قياس throughput أو اختبار كل تهديد أمني أو سلوك عتاد Cisco.
