# RouterOS 7.20.4 — fresh CHR only; apply ONCE using serial Console.
# Before pasting: :global LabPassword "YOUR_OWN_16+_CHAR_PASSWORD"
:global LabPassword
:if ([:len $LabPassword] < 16) do={ :error "Set LabPassword (16+ characters) first" }
/system identity set name=HQ-ACC02-FINANCE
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
/interface bridge add name=br-access protocol-mode=rstp vlan-filtering=no
/interface bridge port add bridge=br-access interface=ether1 ingress-filtering=yes frame-types=admit-only-vlan-tagged
/interface bridge port add bridge=br-access interface=ether2 pvid=60 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes
/interface bridge port add bridge=br-access interface=ether3 pvid=56 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes
/interface bridge port add bridge=br-access interface=ether4 pvid=20 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes
/interface bridge port add bridge=br-access interface=ether5 pvid=20 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes
/interface bridge port add bridge=br-access interface=ether6 pvid=20 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes
/interface bridge port add bridge=br-access interface=ether7 pvid=20 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes
/interface bridge port add bridge=br-access interface=ether8 pvid=20 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes
/interface bridge port add bridge=br-access interface=ether9 pvid=20 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes
/interface bridge port add bridge=br-access interface=ether10 pvid=20 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes
/interface bridge port add bridge=br-access interface=ether11 pvid=20 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes
/interface bridge port add bridge=br-access interface=ether12 pvid=20 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes
/interface bridge port add bridge=br-access interface=ether13 pvid=20 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes
/interface bridge port add bridge=br-access interface=ether14 pvid=20 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes
/interface bridge port add bridge=br-access interface=ether15 pvid=20 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes
/interface bridge vlan add bridge=br-access vlan-ids=20 tagged=ether1 untagged=ether4,ether5,ether6,ether7,ether8,ether9,ether10,ether11,ether12,ether13,ether14,ether15
/interface bridge vlan add bridge=br-access vlan-ids=56 tagged=ether1 untagged=ether3
/interface bridge vlan add bridge=br-access vlan-ids=60 tagged=ether1 untagged=ether2
/interface bridge vlan add bridge=br-access vlan-ids=99 tagged=br-access,ether1
/interface vlan add name=mgmt interface=br-access vlan-id=99
/ip address add address=10.1.99.66/24 interface=mgmt
/ip route add dst-address=0.0.0.0/0 gateway=10.1.99.1
/interface bridge set br-access vlan-filtering=yes
/ip service set ssh disabled=no address=10.1.99.0/24,10.1.99.0/24
/ip firewall filter add chain=input connection-state=established,related action=accept
/ip firewall filter add chain=input connection-state=invalid action=drop
/ip firewall filter add chain=input src-address=10.1.99.0/24 protocol=tcp dst-port=22 action=accept
/ip firewall filter add chain=input src-address=10.1.99.0/24 protocol=tcp dst-port=22 action=accept
/ip firewall filter add chain=input src-address=10.1.99.0/24 protocol=icmp action=accept
/ip firewall filter add chain=input src-address=10.1.99.0/24 protocol=icmp action=accept
/ip firewall filter add chain=input action=drop
/ip settings set ip-forward=no
/system logging action add name=cvremote target=remote remote=10.1.99.20 remote-port=514
/system logging add topics=warning action=cvremote
/system logging add topics=error action=cvremote
/system logging add topics=info action=cvremote
