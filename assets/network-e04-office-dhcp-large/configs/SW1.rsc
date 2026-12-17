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
/interface bridge port add bridge=br-lab interface=ether9 edge=yes
/interface bridge port add bridge=br-lab interface=ether10 edge=yes
/interface bridge port add bridge=br-lab interface=ether11 edge=yes
/interface bridge port add bridge=br-lab interface=ether12 edge=yes
/interface bridge port add bridge=br-lab interface=ether13 edge=yes
/interface bridge port add bridge=br-lab interface=ether14 edge=yes
/interface bridge port add bridge=br-lab interface=ether15 edge=yes
/interface bridge port add bridge=br-lab interface=ether16 edge=yes
/interface bridge port add bridge=br-lab interface=ether17 edge=yes
/interface bridge port add bridge=br-lab interface=ether18 edge=yes
/interface bridge port add bridge=br-lab interface=ether19 edge=yes
/interface bridge port add bridge=br-lab interface=ether20 edge=yes
/interface bridge port add bridge=br-lab interface=ether21 edge=yes
/interface bridge port add bridge=br-lab interface=ether22 edge=yes
/interface bridge port add bridge=br-lab interface=ether25 edge=yes
/interface ethernet set ether23 disabled=yes
/interface ethernet set ether24 disabled=yes
/interface ethernet set ether26 disabled=yes
/interface bridge port print detail without-paging
