# RouterOS 7.20.4 — fresh CHR only; apply ONCE using serial Console.
# Before pasting: :global LabPassword "YOUR_OWN_16+_CHAR_PASSWORD"
:global LabPassword
:if ([:len $LabPassword] < 16) do={ :error "Set LabPassword (16+ characters) first" }
/system identity set name=HQ-SW1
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
/interface bridge add name=br-lan protocol-mode=rstp vlan-filtering=no
/interface bridge port add bridge=br-lan interface=ether1 frame-types=admit-only-vlan-tagged ingress-filtering=yes
/interface bridge port add bridge=br-lan interface=ether2 pvid=10 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes bpdu-guard=yes
/interface bridge port add bridge=br-lan interface=ether3 pvid=10 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes bpdu-guard=yes
/interface bridge port add bridge=br-lan interface=ether4 pvid=20 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes bpdu-guard=yes
/interface bridge port add bridge=br-lan interface=ether5 pvid=20 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes bpdu-guard=yes
/interface bridge port add bridge=br-lan interface=ether6 pvid=30 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes bpdu-guard=yes
/interface bridge port add bridge=br-lan interface=ether7 pvid=99 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged edge=yes bpdu-guard=yes
/interface bridge vlan add bridge=br-lan vlan-ids=10 tagged=br-lan,ether1 untagged=ether2,ether3
/interface bridge vlan add bridge=br-lan vlan-ids=20 tagged=br-lan,ether1 untagged=ether4,ether5
/interface bridge vlan add bridge=br-lan vlan-ids=30 tagged=br-lan,ether1 untagged=ether6
/interface bridge vlan add bridge=br-lan vlan-ids=99 tagged=br-lan,ether1 untagged=ether7
/interface vlan add name=mgmt interface=br-lan vlan-id=99
/ip address add address=10.1.99.10/24 interface=mgmt
/interface bridge set br-lan vlan-filtering=yes
/ip route add dst-address=0.0.0.0/0 gateway=10.1.99.1
/ip firewall filter add chain=input connection-state=established,related action=accept
/ip firewall filter add chain=input connection-state=invalid action=drop
/ip firewall filter add chain=input src-address=10.1.99.0/24 protocol=icmp action=accept
/ip firewall filter add chain=input action=drop comment="Protect switch management"
/interface bridge port print without-paging
/interface bridge vlan print without-paging
/ip address print without-paging
