# RouterOS 7.20.4 — fresh CHR only; apply ONCE using serial Console.
# Before pasting: :global LabPassword "YOUR_OWN_16+_CHAR_PASSWORD"
:global LabPassword
:if ([:len $LabPassword] < 16) do={ :error "Set LabPassword (16+ characters) first" }
/system identity set name=SW1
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
/system note set show-at-login=yes note="Unauthorized Access Prohibited"
/ip settings set ip-forward=no
/interface bridge add name=br-lab protocol-mode=rstp vlan-filtering=no
/interface bridge port add bridge=br-lab interface=ether15 frame-types=admit-only-vlan-tagged ingress-filtering=yes
/interface bridge port add bridge=br-lab interface=ether1 pvid=10 frame-types=admit-only-untagged-and-priority-tagged ingress-filtering=yes edge=yes bpdu-guard=yes
/interface bridge port add bridge=br-lab interface=ether2 pvid=10 frame-types=admit-only-untagged-and-priority-tagged ingress-filtering=yes edge=yes bpdu-guard=yes
/interface bridge port add bridge=br-lab interface=ether3 pvid=10 frame-types=admit-only-untagged-and-priority-tagged ingress-filtering=yes edge=yes bpdu-guard=yes
/interface bridge port add bridge=br-lab interface=ether4 pvid=10 frame-types=admit-only-untagged-and-priority-tagged ingress-filtering=yes edge=yes bpdu-guard=yes
/interface bridge port add bridge=br-lab interface=ether5 pvid=10 frame-types=admit-only-untagged-and-priority-tagged ingress-filtering=yes edge=yes bpdu-guard=yes
/interface bridge port add bridge=br-lab interface=ether6 pvid=20 frame-types=admit-only-untagged-and-priority-tagged ingress-filtering=yes edge=yes bpdu-guard=yes
/interface bridge port add bridge=br-lab interface=ether7 pvid=20 frame-types=admit-only-untagged-and-priority-tagged ingress-filtering=yes edge=yes bpdu-guard=yes
/interface bridge port add bridge=br-lab interface=ether8 pvid=20 frame-types=admit-only-untagged-and-priority-tagged ingress-filtering=yes edge=yes bpdu-guard=yes
/interface bridge port add bridge=br-lab interface=ether9 pvid=20 frame-types=admit-only-untagged-and-priority-tagged ingress-filtering=yes edge=yes bpdu-guard=yes
/interface bridge port add bridge=br-lab interface=ether10 pvid=20 frame-types=admit-only-untagged-and-priority-tagged ingress-filtering=yes edge=yes bpdu-guard=yes
/interface bridge vlan add bridge=br-lab vlan-ids=10 tagged=ether15 untagged=ether1,ether2,ether3,ether4,ether5
/interface bridge vlan add bridge=br-lab vlan-ids=20 tagged=ether15 untagged=ether6,ether7,ether8,ether9,ether10
/interface bridge set br-lab vlan-filtering=yes
/interface ethernet set ether11 disabled=yes
/interface ethernet set ether12 disabled=yes
/interface ethernet set ether13 disabled=yes
/interface ethernet set ether14 disabled=yes
/interface ethernet set ether16 disabled=yes
/interface ethernet set ether17 disabled=yes
/interface ethernet set ether18 disabled=yes
/interface ethernet set ether19 disabled=yes
/interface ethernet set ether20 disabled=yes
/interface ethernet set ether21 disabled=yes
/interface ethernet set ether22 disabled=yes
/interface ethernet set ether23 disabled=yes
/interface ethernet set ether24 disabled=yes
/interface ethernet set ether25 disabled=yes
/interface ethernet set ether26 disabled=yes
/interface bridge port print detail without-paging
/interface bridge vlan print detail without-paging
