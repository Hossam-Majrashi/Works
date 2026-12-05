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
/interface bridge port add bridge=br-lab interface=ether1 edge=yes
/interface bridge port add bridge=br-lab interface=ether2 edge=yes
/interface bridge port add bridge=br-lab interface=ether3 edge=yes
/interface bridge port add bridge=br-lab interface=ether4 edge=yes
/interface bridge port add bridge=br-lab interface=ether5 edge=yes
/interface bridge port add bridge=br-lab interface=ether6 edge=yes
/interface bridge port add bridge=br-lab interface=ether7 edge=yes
/interface bridge port add bridge=br-lab interface=ether8 edge=yes
/interface bridge port add bridge=br-lab interface=ether25 edge=yes
/ip address add address=192.168.10.3/24 interface=br-lab
/ip route add dst-address=0.0.0.0/0 gateway=192.168.10.1
/interface ethernet set ether9 disabled=yes
/interface ethernet set ether10 disabled=yes
/interface ethernet set ether11 disabled=yes
/interface ethernet set ether12 disabled=yes
/interface ethernet set ether13 disabled=yes
/interface ethernet set ether14 disabled=yes
/interface ethernet set ether15 disabled=yes
/interface ethernet set ether16 disabled=yes
/interface ethernet set ether17 disabled=yes
/interface ethernet set ether18 disabled=yes
/interface ethernet set ether19 disabled=yes
/interface ethernet set ether20 disabled=yes
/interface ethernet set ether21 disabled=yes
/interface ethernet set ether22 disabled=yes
/interface ethernet set ether23 disabled=yes
/interface ethernet set ether24 disabled=yes
/interface ethernet set ether26 disabled=yes
/interface bridge port print detail without-paging
