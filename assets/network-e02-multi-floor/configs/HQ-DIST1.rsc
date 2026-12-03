# RouterOS 7.20.4 — fresh CHR only; apply ONCE using serial Console.
# Before pasting: :global LabPassword "YOUR_OWN_16+_CHAR_PASSWORD"
:global LabPassword
:if ([:len $LabPassword] < 16) do={ :error "Set LabPassword (16+ characters) first" }
/system identity set name=HQ-DIST1
/user set [find name=admin] password=$LabPassword
/ip service disable [find where dynamic=no]
/ip dhcp-client remove [find]
/tool bandwidth-server set enabled=no
/tool romon set enabled=no
# Network management disabled; GNS3 serial console remains available.
/tool mac-server set allowed-interface-list=none
/tool mac-server mac-winbox set allowed-interface-list=none
/ip neighbor discovery-settings set discover-interface-list=none
# IPv6 is outside this IPv4-only lab; disable it to avoid a policy bypass.
/ipv6 settings set disable-ipv6=yes
/interface bridge add name=br-dist protocol-mode=rstp vlan-filtering=no
/interface bridge port add bridge=br-dist interface=ether1 ingress-filtering=yes frame-types=admit-only-vlan-tagged
/interface bridge port add bridge=br-dist interface=ether2 ingress-filtering=yes frame-types=admit-only-vlan-tagged
/interface bridge port add bridge=br-dist interface=ether3 ingress-filtering=yes frame-types=admit-only-vlan-tagged
/interface bridge port add bridge=br-dist interface=ether4 ingress-filtering=yes frame-types=admit-only-vlan-tagged
/interface bridge port add bridge=br-dist interface=ether5 ingress-filtering=yes frame-types=admit-only-vlan-tagged
/interface bridge port add bridge=br-dist interface=ether6 ingress-filtering=yes frame-types=admit-only-vlan-tagged
/interface bridge port add bridge=br-dist interface=ether7 ingress-filtering=yes frame-types=admit-only-vlan-tagged
/interface bridge port add bridge=br-dist interface=ether8 ingress-filtering=yes frame-types=admit-only-vlan-tagged
/interface bridge port add bridge=br-dist interface=ether9 ingress-filtering=yes frame-types=admit-only-vlan-tagged
/interface bridge port add bridge=br-dist interface=ether10 ingress-filtering=yes frame-types=admit-only-vlan-tagged
/interface bridge port add bridge=br-dist interface=ether11 ingress-filtering=yes frame-types=admit-only-vlan-tagged
/interface bridge port add bridge=br-dist interface=ether12 ingress-filtering=yes frame-types=admit-only-vlan-tagged
/interface bridge vlan add bridge=br-dist vlan-ids=10 tagged=ether1,ether2,ether3,ether4,ether5,ether6,ether7,ether8,ether9,ether10,ether11,ether12
/interface bridge vlan add bridge=br-dist vlan-ids=20 tagged=ether1,ether2,ether3,ether4,ether5,ether6,ether7,ether8,ether9,ether10,ether11,ether12
/interface bridge vlan add bridge=br-dist vlan-ids=21 tagged=ether1,ether2,ether3,ether4,ether5,ether6,ether7,ether8,ether9,ether10,ether11,ether12
/interface bridge vlan add bridge=br-dist vlan-ids=22 tagged=ether1,ether2,ether3,ether4,ether5,ether6,ether7,ether8,ether9,ether10,ether11,ether12
/interface bridge vlan add bridge=br-dist vlan-ids=23 tagged=ether1,ether2,ether3,ether4,ether5,ether6,ether7,ether8,ether9,ether10,ether11,ether12
/interface bridge vlan add bridge=br-dist vlan-ids=24 tagged=ether1,ether2,ether3,ether4,ether5,ether6,ether7,ether8,ether9,ether10,ether11,ether12
/interface bridge vlan add bridge=br-dist vlan-ids=30 tagged=ether1,ether2,ether3,ether4,ether5,ether6,ether7,ether8,ether9,ether10,ether11,ether12
/interface bridge vlan add bridge=br-dist vlan-ids=40 tagged=ether1,ether2,ether3,ether4,ether5,ether6,ether7,ether8,ether9,ether10,ether11,ether12
/interface bridge vlan add bridge=br-dist vlan-ids=56 tagged=ether1,ether2,ether3,ether4,ether5,ether6,ether7,ether8,ether9,ether10,ether11,ether12
/interface bridge vlan add bridge=br-dist vlan-ids=57 tagged=ether1,ether2,ether3,ether4,ether5,ether6,ether7,ether8,ether9,ether10,ether11,ether12
/interface bridge vlan add bridge=br-dist vlan-ids=60 tagged=ether1,ether2,ether3,ether4,ether5,ether6,ether7,ether8,ether9,ether10,ether11,ether12
/interface bridge vlan add bridge=br-dist vlan-ids=99 tagged=br-dist,ether1,ether2,ether3,ether4,ether5,ether6,ether7,ether8,ether9,ether10,ether11,ether12
/interface vlan add name=mgmt interface=br-dist vlan-id=99
/ip address add address=10.1.99.3/24 interface=mgmt
/ip route add dst-address=0.0.0.0/0 gateway=10.1.99.1
/interface bridge set br-dist vlan-filtering=yes
/ip service set ssh disabled=no address=10.1.99.0/24,10.1.99.0/24
/ip firewall filter add chain=input connection-state=established,related action=accept
/ip firewall filter add chain=input connection-state=invalid action=drop
/ip firewall filter add chain=input src-address=10.1.99.0/24 protocol=tcp dst-port=22 action=accept
/ip firewall filter add chain=input src-address=10.1.99.0/24 protocol=tcp dst-port=22 action=accept
/ip firewall filter add chain=input src-address=10.1.99.0/24 protocol=icmp action=accept
/ip firewall filter add chain=input src-address=10.1.99.0/24 protocol=icmp action=accept
/ip firewall filter add chain=input action=drop
/ip settings set ip-forward=no
/system logging action add name=cvremote target=remote remote=10.1.40.10 remote-port=514
/system logging add topics=warning action=cvremote
/system logging add topics=error action=cvremote
/system logging add topics=info action=cvremote
