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
/interface bridge add name=br-lan protocol-mode=rstp
/interface bridge port add bridge=br-lan interface=ether1
/interface bridge port add bridge=br-lan interface=ether2
/interface bridge port add bridge=br-lan interface=ether3
/interface bridge port add bridge=br-lan interface=ether4
/ip address add address=10.1.10.10/24 interface=br-lan
/ip route add dst-address=0.0.0.0/0 gateway=10.1.10.1
/interface bridge port print without-paging
/interface bridge vlan print without-paging
/ip address print without-paging
