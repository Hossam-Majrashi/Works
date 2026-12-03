# RouterOS 7.20.4 — fresh CHR only; apply ONCE using serial Console.
# Before pasting: :global LabPassword "YOUR_OWN_16+_CHAR_PASSWORD"
:global LabPassword
:if ([:len $LabPassword] < 16) do={ :error "Set LabPassword (16+ characters) first" }
/system identity set name=LAB-ISP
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
/interface bridge add name=loop protocol-mode=none
/ip address add address=198.18.255.1/32 interface=loop
/ip dns set allow-remote-requests=yes
/ip dns static add name=wan.test address=198.18.255.1
/ip address add address=198.18.0.1/24 interface=ether4
/ip dns static add name=portal.e12.test address=203.0.113.6
/ip address add address=192.0.2.5/30 interface=ether1
/ip route add dst-address=203.0.113.4/30 gateway=192.0.2.6
/ip address add address=192.0.2.9/30 interface=ether2
/ip route add dst-address=203.0.113.8/30 gateway=192.0.2.10
/ip address add address=192.0.2.13/30 interface=ether3
/ip route add dst-address=203.0.113.12/30 gateway=192.0.2.14
