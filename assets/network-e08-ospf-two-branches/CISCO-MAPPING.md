# المقابلة بين Packet Tracer وGNS3

- خادما Packet Tracer `Server0` و`Server1` نُفذا كأجهزة CHR مخصصة (`DHCP-SRV1` و`DHCP-SRV2`) مع `ip-forward=no` لتوزيع DHCP فعليًا على الشبكتين.
- تم ضبط عنوان الإدارة على `br-lab` في SW1 (.10.3) وSW2 (.20.3) مع البوابة الافتراضية، كما في `OSPF-test.txt`.
- تم توحيد وصلة 10.0.0.0/30 بين R1 وR2 على `ether2` لإصلاح عدم تطابق المنفذ في الملف الأصلي.
