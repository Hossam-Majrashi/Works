# RouterOS 7.20.4 — fresh CHR only; apply ONCE using serial Console.
# Before pasting: :global LabPassword "YOUR_OWN_16+_CHAR_PASSWORD"
:global LabPassword
:if ([:len $LabPassword] < 16) do={ :error "Set LabPassword (16+ characters) first" }
/system identity set name=R1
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
/ip settings set ip-forward=yes
/ip address add address=192.168.10.1/24 interface=ether1
/ip address add address=10.0.0.1/30 interface=ether2
/routing ospf instance add name=ospf-v2 version=2 router-id=1.1.1.1
/routing ospf area add name=backbone instance=ospf-v2 area-id=0.0.0.0
/routing ospf interface-template add area=backbone interfaces=ether2 networks=10.0.0.0/30 type=broadcast
/routing ospf interface-template add area=backbone interfaces=ether1 networks=192.168.10.0/24 passive
/ip firewall filter add chain=input connection-state=established,related action=accept
/ip firewall filter add chain=input connection-state=invalid action=drop
/ip firewall filter add chain=input in-interface=ether2 src-address=10.0.0.2 protocol=ospf action=accept comment="OSPF peer"
/ip firewall filter add chain=input protocol=icmp src-address=192.168.0.0/16 action=accept
/ip firewall filter add chain=input protocol=icmp src-address=10.0.0.0/30 action=accept
/ip firewall filter add chain=input action=drop
/routing ospf neighbor print detail without-paging
/ip route print detail without-paging
