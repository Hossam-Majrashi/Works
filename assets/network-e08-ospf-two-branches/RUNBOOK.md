# التشخيص والتسليم

- افحص وصلات الأجهزة والمنافذ، ثم `show ip` على VPCS و`/ip address print` على CHR.
- في ملف Packet Tracer الأصلي كان الكابل على Serial0/0/0 بينما العناوين 10.0.0.1/30 على Gi0/1؛ تم توحيدها في GNS3 على ether2.

## اختبارات القبول المتوقعة

### جيرة OSPF Full وتبادل مساري الفرعين
```text
/routing ospf neighbor print detail without-paging
/ip route print detail without-paging
```
ظهور الجار بحالة Full وتعلم 192.168.20.0/24 على R1 و192.168.10.0/24 على R2.

### توزيع DHCP من الخادمين المستقلين والاتصال بين الفرعين
```text
ip dhcp
show ip
ping 192.168.20.10 -c 3
ping 192.168.20.3 -c 3
```
استلام عنوان من .10.20–69 أو .20.20–69 ونجاح Ping إلى طابعة وسويتش الفرع الآخر.
