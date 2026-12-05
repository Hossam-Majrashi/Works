# التشخيص والتسليم

- افحص وصلات الأجهزة والمنافذ، ثم `show ip` على VPCS و`/ip address print` على CHR.
- إذا استجاب HR لـ IT وفشل IT->HR، تأكد أن قاعدة established,related تسبق قاعدة drop in-interface=vlan10.

## اختبارات القبول المتوقعة

### حصول الأقسام الثلاثة على عناوين DHCP
```text
/ip dhcp-server lease print without-paging
```
حصول HR على .10.x وSALES على .20.x وIT على .30.x.

### إثبات منع HR -> IT والسماح لـ IT -> HR وHR -> SALES
```text
# From HR-PC1: ping IT-PC1 (must fail) & SALES-PC1 (must pass)
# From IT-PC1: ping HR-PC1 (must pass)
```
فشل Ping من HR إلى IT بنسبة 100%، ونجاحه من HR إلى SALES ومن IT إلى HR.
