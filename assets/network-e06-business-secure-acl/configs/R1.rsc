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
/interface list add name=LAN
/interface vlan add name=vlan10 interface=ether1 vlan-id=10
/interface vlan add name=vlan20 interface=ether1 vlan-id=20
/interface vlan add name=vlan30 interface=ether1 vlan-id=30
/interface list member add list=LAN interface=vlan10
/interface list member add list=LAN interface=vlan20
/interface list member add list=LAN interface=vlan30
/ip address add address=192.168.10.1/24 interface=vlan10
/ip address add address=192.168.20.1/24 interface=vlan20
/ip address add address=192.168.30.1/24 interface=vlan30
/ip pool add name=HR ranges=192.168.10.2-192.168.10.254
/ip pool add name=SALES ranges=192.168.20.2-192.168.20.254
/ip pool add name=IT ranges=192.168.30.2-192.168.30.254
/ip dhcp-server add name=dhcp-hr interface=vlan10 address-pool=HR lease-time=8h disabled=no
/ip dhcp-server add name=dhcp-sales interface=vlan20 address-pool=SALES lease-time=8h disabled=no
/ip dhcp-server add name=dhcp-it interface=vlan30 address-pool=IT lease-time=8h disabled=no
/ip dhcp-server network add address=192.168.10.0/24 gateway=192.168.10.1
/ip dhcp-server network add address=192.168.20.0/24 gateway=192.168.20.1
/ip dhcp-server network add address=192.168.30.0/24 gateway=192.168.30.1
/ip firewall filter add chain=input connection-state=established,related action=accept
/ip firewall filter add chain=input connection-state=invalid action=drop
/ip firewall filter add chain=input in-interface-list=LAN protocol=udp dst-port=67 action=accept
/ip firewall filter add chain=input in-interface-list=LAN protocol=icmp action=accept
/ip firewall filter add chain=input action=drop
/ip firewall filter add chain=forward connection-state=established,related action=accept
/ip firewall filter add chain=forward connection-state=invalid action=drop
/ip firewall filter add chain=forward in-interface=vlan10 dst-address=192.168.30.0/24 action=drop comment="Block HR to IT"
/ip firewall filter add chain=forward in-interface-list=LAN out-interface-list=LAN action=accept
/ip firewall filter add chain=forward action=drop
/ip firewall filter print without-paging
