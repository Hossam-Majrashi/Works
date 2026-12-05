# المقابلة بين Packet Tracer وGNS3

- أوامر Cisco `vlan 10` و`switchport access vlan 10` تقابلها في RouterOS إضافة منافذ Bridge بـ `pvid=10` وجدول `/interface bridge vlan` وتفعيل `vlan-filtering=yes`.
- تم تثبيت `ip-forward=no` لضمان عمل السويتش في الطبقة الثانية فقط كما في Switch 2960.
