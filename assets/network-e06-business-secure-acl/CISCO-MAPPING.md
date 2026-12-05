# المقابلة بين Packet Tracer وGNS3

- في ملف `Business Secure Network Design/1.pkt` كانت الأجهزة موضوعة دون كابلات؛ استُكمل الربط والإعدادات حرفيًا من `Business Secure Network Design.txt`.
- قائمة `access-list 100 deny ip 192.168.10.0 0.0.0.255 192.168.30.0 0.0.0.255` في Cisco نُفذت في RouterOS عبر Stateful `chain=forward` مع قبول `established,related` أولًا كي تعمل ردود IT -> HR بسلاسة.
- تم تفعيل `edge=yes bpdu-guard=yes` على منافذ الحواسيب لحماية السويتش من الحلقات.
