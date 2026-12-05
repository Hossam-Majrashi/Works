# المقابلة بين Packet Tracer وGNS3

- في Packet Tracer استخدم المشروع Router 1941 وSwitch 2960 و6 PCs وPrinter؛ في GNS3 نُفّذت بـ CHR للراوتر والسويتش وVPCS للحواسيب والطابعة.
- أمر Cisco `ip dhcp excluded-address 192.168.1.1 192.168.1.10` يقابله في RouterOS تحديد `ranges=192.168.1.11-192.168.1.254` في `/ip pool`.
- تم الحفاظ على منافذ التوصيل: Gi0/0 للراوتر يقابل ether1، ومنفذ السويتش Gi0/1 يقابل ether25، ومنافذ الحواسيب والطابعة على ether1–ether7.
