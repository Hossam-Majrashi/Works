# RouterOS 7.20.4 — fresh CHR only; apply ONCE using serial Console.
# Before pasting: :global LabPassword "YOUR_OWN_16+_CHAR_PASSWORD"
:global LabPassword
:if ([:len $LabPassword] < 16) do={ :error "Set LabPassword (16+ characters) first" }
/system identity set name=BR-R1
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
/interface list add name=LAN
/interface list add name=WAN
/interface list add name=SITE
/interface vlan add name=vlan10 interface=ether1 vlan-id=10
/interface list member add list=LAN interface=vlan10
/ip address add address=10.2.10.1/24 interface=vlan10
/ip pool add name=pool10 ranges=10.2.10.100-10.2.10.199
/ip dhcp-server add name=dhcp10 interface=vlan10 address-pool=pool10 lease-time=8h disabled=no
/ip dhcp-server network add address=10.2.10.0/24 gateway=10.2.10.1 dns-server=10.2.10.1
/interface vlan add name=vlan99 interface=ether1 vlan-id=99
/interface list member add list=LAN interface=vlan99
/ip address add address=10.2.99.1/24 interface=vlan99
/ip pool add name=pool99 ranges=10.2.99.100-10.2.99.199
/ip dhcp-server add name=dhcp99 interface=vlan99 address-pool=pool99 lease-time=8h disabled=no
/ip dhcp-server network add address=10.2.99.0/24 gateway=10.2.99.1 dns-server=10.2.99.1
/ip dns set allow-remote-requests=yes
# DNS lab record only; no public resolver or live internet dependency.
/ip dns static add name=training.example.test address=203.0.113.10
/ip address add address=10.255.0.2/30 interface=ether3
/interface list member add list=SITE interface=ether3
/ip route add dst-address=10.1.0.0/16 gateway=10.255.0.1 comment="Branch private link"
/ip address add address=198.51.100.2/30 interface=ether2
/interface list member add list=WAN interface=ether2
/ip route add dst-address=0.0.0.0/0 gateway=198.51.100.1
/ip firewall nat add chain=srcnat out-interface-list=WAN action=masquerade comment="Simulated internet only"
/ip firewall filter add chain=input connection-state=established,related action=accept
/ip firewall filter add chain=input connection-state=invalid action=drop
/ip firewall filter add chain=input in-interface-list=LAN protocol=udp dst-port=67 action=accept comment="DHCP"
/ip firewall filter add chain=input in-interface-list=LAN protocol=udp dst-port=53 action=accept comment="DNS UDP"
/ip firewall filter add chain=input in-interface-list=LAN protocol=tcp dst-port=53 action=accept comment="DNS TCP"
/ip firewall filter add chain=input src-address=10.2.99.0/24 in-interface=vlan99 protocol=icmp action=accept comment="Management ping"
/ip firewall filter add chain=input action=drop comment="Default deny input"
/ip firewall filter add chain=forward connection-state=established,related action=accept
/ip firewall filter add chain=forward connection-state=invalid action=drop
/ip firewall address-list add list=PRIVATE address=10.0.0.0/8
/ip firewall address-list add list=PRIVATE address=172.16.0.0/12
/ip firewall address-list add list=PRIVATE address=192.168.0.0/16
/ip firewall filter add chain=forward in-interface=vlan99 src-address=10.2.99.0/24 action=accept comment="Local support management"
/ip firewall filter add chain=forward in-interface-list=LAN src-address=10.2.10.0/24 out-interface-list=SITE action=accept
/ip firewall filter add chain=forward in-interface-list=SITE dst-address=10.2.10.0/24 action=accept
/ip firewall filter add chain=forward in-interface-list=LAN out-interface-list=WAN action=accept comment="Outbound NAT traffic"
/ip firewall filter add chain=forward action=drop comment="Default deny routed traffic"
/ip address print without-paging
/ip route print without-paging
/ip dhcp-server lease print without-paging
/ip firewall filter print stats without-paging
