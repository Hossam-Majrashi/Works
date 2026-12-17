# التشخيص والتسليم

- افحص وصلات الأجهزة والمنافذ، ثم `show ip` على VPCS و`/ip address print` على CHR.
- إذا نجح Ping بين VLAN 10 وVLAN 20، تحقق من تفعيل vlan-filtering=yes على Bridge أو وجود عنوان خطأ.

## اختبارات القبول المتوقعة

### التحقق من جدول Bridge VLAN على SW1
```text
/interface bridge vlan print detail without-paging
```
ether1,ether2 غير موسومتين في VLAN 10؛ ether3,ether4 غير موسومتين في VLAN 20.

### نجاح الاتصال داخل كل قسم وفشله بين القسمين
```text
ping 192.168.10.11 -c 3
ping 192.168.20.10 -c 3
```
من PC1: ينجح إلى PC2 (192.168.10.11) ويفشل إلى PC3 (192.168.20.10).
