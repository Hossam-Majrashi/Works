# المقابلة بين Packet Tracer وGNS3

- واجهة الراوتر الفرعية `GigabitEthernet0/0.10` و`encapsulation dot1Q 10` تقابلها `/interface vlan add name=vlan10 interface=ether1 vlan-id=10`.
- منفذ السويتش `Fa0/15` المضبوط كـ Trunk في `Project 2.pkt` قوبل بـ `ether15` على SW1.
- تم تصحيح تعارض IP جهازي PC0 (.10.1) وPC5(1) (.20.1) مع عنواني الراوتر ليصبحا .10.11 و.20.11.
