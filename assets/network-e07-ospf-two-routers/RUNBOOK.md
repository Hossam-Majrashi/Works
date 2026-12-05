# التشخيص والتسليم

- افحص وصلات الأجهزة والمنافذ، ثم `show ip` على VPCS و`/ip address print` على CHR.
- إذا لم تظهر جيرة Full، افحص قاعدة input التي تسمح ببروتوكول ospf على ether1 وتطابق area-id 0.0.0.0.

## اختبارات القبول المتوقعة

### قيام جيرة OSPF Full وتعلم المسار البعيد
```text
/routing ospf neighbor print detail without-paging
/ip route print detail without-paging
```
حالة Full على ether1 وتعلم 192.168.2.0/24 في R1 و192.168.1.0/24 في R2.

### اختبار Ping بين الشبكتين واختبار انقطاع الوصلة
```text
ping 192.168.2.2 -c 3
ping 192.168.2.6 -c 3
```
نجاح الاتصال بين PC1 والطابعة/الحواسيب في الشبكة الثانية قبل القطع وبعد الاستعادة.
