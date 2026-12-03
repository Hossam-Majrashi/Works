# RouterOS 7.20.4 — fresh CHR only; apply ONCE using serial Console.
# Before pasting: :global LabPassword "YOUR_OWN_16+_CHAR_PASSWORD"
:global LabPassword
:if ([:len $LabPassword] < 16) do={ :error "Set LabPassword (16+ characters) first" }
/system identity set name=HQ-FW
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
/interface list member add list=WAN interface=ether1
/ip address add address=203.0.113.6/30 interface=ether1
/ip route add dst-address=0.0.0.0/0 gateway=203.0.113.5
/ip service set ssh disabled=no address=10.1.99.0/24,10.1.99.0/24
/ip dns set allow-remote-requests=yes servers=10.1.40.10
/interface vlan add name=vlan10 vlan-id=10 interface=ether2
/interface list member add list=LAN interface=vlan10
/ip address add address=10.1.10.1/24 interface=vlan10
/ip pool add name=pool10 ranges=10.1.10.100-10.1.10.249
/ip dhcp-server add name=dhcp10 interface=vlan10 address-pool=pool10 lease-time=8h disabled=no
/ip dhcp-server network add address=10.1.10.0/24 gateway=10.1.10.1 dns-server=10.1.10.1
/interface vlan add name=vlan20 vlan-id=20 interface=ether2
/interface list member add list=LAN interface=vlan20
/ip address add address=10.1.20.1/24 interface=vlan20
/ip pool add name=pool20 ranges=10.1.20.100-10.1.20.249
/ip dhcp-server add name=dhcp20 interface=vlan20 address-pool=pool20 lease-time=8h disabled=no
/ip dhcp-server network add address=10.1.20.0/24 gateway=10.1.20.1 dns-server=10.1.20.1
/interface vlan add name=vlan21 vlan-id=21 interface=ether2
/interface list member add list=LAN interface=vlan21
/ip address add address=10.1.21.1/24 interface=vlan21
/ip pool add name=pool21 ranges=10.1.21.100-10.1.21.249
/ip dhcp-server add name=dhcp21 interface=vlan21 address-pool=pool21 lease-time=8h disabled=no
/ip dhcp-server network add address=10.1.21.0/24 gateway=10.1.21.1 dns-server=10.1.21.1
/interface vlan add name=vlan22 vlan-id=22 interface=ether2
/interface list member add list=LAN interface=vlan22
/ip address add address=10.1.22.1/24 interface=vlan22
/ip pool add name=pool22 ranges=10.1.22.100-10.1.22.249
/ip dhcp-server add name=dhcp22 interface=vlan22 address-pool=pool22 lease-time=8h disabled=no
/ip dhcp-server network add address=10.1.22.0/24 gateway=10.1.22.1 dns-server=10.1.22.1
/interface vlan add name=vlan23 vlan-id=23 interface=ether2
/interface list member add list=LAN interface=vlan23
/ip address add address=10.1.23.1/24 interface=vlan23
/ip pool add name=pool23 ranges=10.1.23.100-10.1.23.249
/ip dhcp-server add name=dhcp23 interface=vlan23 address-pool=pool23 lease-time=8h disabled=no
/ip dhcp-server network add address=10.1.23.0/24 gateway=10.1.23.1 dns-server=10.1.23.1
/interface vlan add name=vlan24 vlan-id=24 interface=ether2
/interface list member add list=LAN interface=vlan24
/ip address add address=10.1.24.1/24 interface=vlan24
/ip pool add name=pool24 ranges=10.1.24.100-10.1.24.249
/ip dhcp-server add name=dhcp24 interface=vlan24 address-pool=pool24 lease-time=8h disabled=no
/ip dhcp-server network add address=10.1.24.0/24 gateway=10.1.24.1 dns-server=10.1.24.1
/interface vlan add name=vlan30 vlan-id=30 interface=ether2
/interface list member add list=LAN interface=vlan30
/ip address add address=10.1.30.1/24 interface=vlan30
/ip pool add name=pool30 ranges=10.1.30.100-10.1.30.249
/ip dhcp-server add name=dhcp30 interface=vlan30 address-pool=pool30 lease-time=8h disabled=no
/ip dhcp-server network add address=10.1.30.0/24 gateway=10.1.30.1 dns-server=10.1.30.1
/interface vlan add name=vlan40 vlan-id=40 interface=ether2
/interface list member add list=LAN interface=vlan40
/ip address add address=10.1.40.1/24 interface=vlan40
/interface vlan add name=vlan50 vlan-id=50 interface=ether2
/interface list member add list=LAN interface=vlan50
/ip address add address=10.1.50.1/24 interface=vlan50
/ip pool add name=pool50 ranges=10.1.50.100-10.1.50.249
/ip dhcp-server add name=dhcp50 interface=vlan50 address-pool=pool50 lease-time=8h disabled=no
/ip dhcp-server network add address=10.1.50.0/24 gateway=10.1.50.1 dns-server=10.1.50.1
/interface vlan add name=vlan56 vlan-id=56 interface=ether2
/interface list member add list=LAN interface=vlan56
/ip address add address=10.1.56.1/24 interface=vlan56
/interface vlan add name=vlan57 vlan-id=57 interface=ether2
/interface list member add list=LAN interface=vlan57
/ip address add address=10.1.57.1/24 interface=vlan57
/interface vlan add name=vlan60 vlan-id=60 interface=ether2
/interface list member add list=LAN interface=vlan60
/ip address add address=10.1.60.1/24 interface=vlan60
/ip pool add name=pool60 ranges=10.1.60.100-10.1.60.249
/ip dhcp-server add name=dhcp60 interface=vlan60 address-pool=pool60 lease-time=8h disabled=no
/ip dhcp-server network add address=10.1.60.0/24 gateway=10.1.60.1 dns-server=10.1.60.1
/interface vlan add name=vlan80 vlan-id=80 interface=ether3
/interface list member add list=LAN interface=vlan80
/ip address add address=10.1.80.1/24 interface=vlan80
/interface vlan add name=vlan99 vlan-id=99 interface=ether2
/interface list member add list=LAN interface=vlan99
/ip address add address=10.1.99.1/24 interface=vlan99
/ip pool add name=pool99 ranges=10.1.99.100-10.1.99.249
/ip dhcp-server add name=dhcp99 interface=vlan99 address-pool=pool99 lease-time=8h disabled=no
/ip dhcp-server network add address=10.1.99.0/24 gateway=10.1.99.1 dns-server=10.1.99.1
/interface vlan add name=vlan98 vlan-id=98 interface=ether3
/interface list member add list=LAN interface=vlan98
/ip address add address=10.1.98.1/24 interface=vlan98
/ip firewall filter add chain=input connection-state=established,related action=accept
/ip firewall filter add chain=input connection-state=invalid action=drop
/ip firewall filter add chain=input in-interface-list=LAN protocol=udp dst-port=67 action=accept
/ip firewall filter add chain=input in-interface-list=LAN protocol=udp dst-port=53 action=accept
/ip firewall filter add chain=input in-interface-list=LAN protocol=tcp dst-port=53 action=accept
/ip firewall filter add chain=input in-interface-list=LAN protocol=icmp action=accept
/ip firewall filter add chain=input in-interface=vlan99 src-address=10.1.99.0/24 protocol=tcp dst-port=22 action=accept
/interface wireguard add name=wg-sites listen-port=51820 mtu=1420
/ip address add address=10.254.0.1/24 interface=wg-sites
/ip firewall filter add chain=input in-interface=ether1 src-address=203.0.113.10 protocol=udp dst-port=51820 action=accept
/ip firewall filter add chain=input in-interface=ether1 src-address=203.0.113.14 protocol=udp dst-port=51820 action=accept
/ip firewall filter add chain=input in-interface=wg-sites src-address=10.1.99.0/24 protocol=tcp dst-port=22 action=accept
/ip firewall filter add chain=input in-interface=wg-sites src-address=10.254.0.0/24 protocol=icmp action=accept
/ip firewall filter add chain=input action=drop comment="INPUT default deny"
/ip firewall filter add chain=forward connection-state=established,related action=accept
/ip firewall filter add chain=forward connection-state=invalid action=drop
/ip firewall filter add chain=forward src-address=10.1.30.0/24 dst-address=10.0.0.0/8 action=drop comment="GUEST internal deny"
/ip firewall filter add chain=forward src-address=10.1.30.0/24 dst-address=172.16.0.0/12 action=drop comment="GUEST internal deny"
/ip firewall filter add chain=forward src-address=10.1.30.0/24 dst-address=192.168.0.0/16 action=drop comment="GUEST internal deny"
/ip firewall filter add chain=forward src-address=10.1.99.0/24 dst-address=10.0.0.0/8 in-interface=vlan99 action=accept comment="Local operations to internal lab zones"
/ip firewall filter add chain=forward src-address=10.0.0.0/8 dst-address=10.1.40.10 protocol=udp dst-port=53,123 action=accept comment="Corporate DNS and lab NTP"
/ip firewall filter add chain=forward src-address=10.0.0.0/8 dst-address=10.1.40.10 protocol=tcp dst-port=53 action=accept comment="Corporate DNS TCP"
/ip firewall filter add chain=forward src-address=10.1.10.0/24 dst-address=10.1.40.20 protocol=tcp dst-port=443 action=accept comment="Application connectivity fixture only"
/ip firewall filter add chain=forward src-address=10.1.10.0/24 dst-address=10.1.40.10 protocol=tcp dst-port=445 action=accept comment="Authenticated company file share"
/ip firewall filter add chain=forward src-address=10.1.20.0/24 dst-address=10.1.40.20 protocol=tcp dst-port=443 action=accept comment="Application connectivity fixture only"
/ip firewall filter add chain=forward src-address=10.1.20.0/24 dst-address=10.1.40.10 protocol=tcp dst-port=445 action=accept comment="Authenticated company file share"
/ip firewall filter add chain=forward src-address=10.1.21.0/24 dst-address=10.1.40.20 protocol=tcp dst-port=443 action=accept comment="Application connectivity fixture only"
/ip firewall filter add chain=forward src-address=10.1.21.0/24 dst-address=10.1.40.10 protocol=tcp dst-port=445 action=accept comment="Authenticated company file share"
/ip firewall filter add chain=forward src-address=10.1.22.0/24 dst-address=10.1.40.20 protocol=tcp dst-port=443 action=accept comment="Application connectivity fixture only"
/ip firewall filter add chain=forward src-address=10.1.22.0/24 dst-address=10.1.40.10 protocol=tcp dst-port=445 action=accept comment="Authenticated company file share"
/ip firewall filter add chain=forward src-address=10.1.23.0/24 dst-address=10.1.40.20 protocol=tcp dst-port=443 action=accept comment="Application connectivity fixture only"
/ip firewall filter add chain=forward src-address=10.1.23.0/24 dst-address=10.1.40.10 protocol=tcp dst-port=445 action=accept comment="Authenticated company file share"
/ip firewall filter add chain=forward src-address=10.1.24.0/24 dst-address=10.1.40.20 protocol=tcp dst-port=443 action=accept comment="Application connectivity fixture only"
/ip firewall filter add chain=forward src-address=10.1.24.0/24 dst-address=10.1.40.10 protocol=tcp dst-port=445 action=accept comment="Authenticated company file share"
/ip firewall filter add chain=forward src-address=10.1.50.0/24 dst-address=10.1.40.20 protocol=tcp dst-port=443 action=accept comment="Application connectivity fixture only"
/ip firewall filter add chain=forward src-address=10.1.60.0/24 dst-address=10.1.60.10 protocol=udp dst-port=5060,10000-10100 action=accept comment="SIP and RTP to PBX only"
/ip firewall filter add chain=forward src-address=10.1.60.10 dst-address=10.1.60.0/24 protocol=udp dst-port=5060,10000-10100 action=accept comment="PBX media return and signalling"
/ip firewall filter add chain=forward src-address=10.2.10.0/24 dst-address=10.1.40.20 protocol=tcp dst-port=443 action=accept comment="Application connectivity fixture only"
/ip firewall filter add chain=forward src-address=10.2.10.0/24 dst-address=10.1.40.10 protocol=tcp dst-port=445 action=accept comment="Authenticated company file share"
/ip firewall filter add chain=forward src-address=10.2.24.0/24 dst-address=10.1.40.20 protocol=tcp dst-port=443 action=accept comment="Application connectivity fixture only"
/ip firewall filter add chain=forward src-address=10.2.24.0/24 dst-address=10.1.40.10 protocol=tcp dst-port=445 action=accept comment="Authenticated company file share"
/ip firewall filter add chain=forward src-address=10.2.50.0/24 dst-address=10.1.40.20 protocol=tcp dst-port=443 action=accept comment="Application connectivity fixture only"
/ip firewall filter add chain=forward src-address=10.2.60.0/24 dst-address=10.1.60.10 protocol=udp dst-port=5060,10000-10100 action=accept comment="SIP and RTP to PBX only"
/ip firewall filter add chain=forward src-address=10.1.60.10 dst-address=10.2.60.0/24 protocol=udp dst-port=5060,10000-10100 action=accept comment="PBX media return and signalling"
/ip firewall filter add chain=forward src-address=10.3.10.0/24 dst-address=10.1.40.20 protocol=tcp dst-port=443 action=accept comment="Application connectivity fixture only"
/ip firewall filter add chain=forward src-address=10.3.10.0/24 dst-address=10.1.40.10 protocol=tcp dst-port=445 action=accept comment="Authenticated company file share"
/ip firewall filter add chain=forward src-address=10.3.24.0/24 dst-address=10.1.40.20 protocol=tcp dst-port=443 action=accept comment="Application connectivity fixture only"
/ip firewall filter add chain=forward src-address=10.3.24.0/24 dst-address=10.1.40.10 protocol=tcp dst-port=445 action=accept comment="Authenticated company file share"
/ip firewall filter add chain=forward src-address=10.3.50.0/24 dst-address=10.1.40.20 protocol=tcp dst-port=443 action=accept comment="Application connectivity fixture only"
/ip firewall filter add chain=forward src-address=10.3.60.0/24 dst-address=10.1.60.10 protocol=udp dst-port=5060,10000-10100 action=accept comment="SIP and RTP to PBX only"
/ip firewall filter add chain=forward src-address=10.1.60.10 dst-address=10.3.60.0/24 protocol=udp dst-port=5060,10000-10100 action=accept comment="PBX media return and signalling"
/ip firewall filter add chain=forward src-address=10.1.10.0/24 dst-address=10.1.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.20.0/24 dst-address=10.1.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.21.0/24 dst-address=10.1.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.22.0/24 dst-address=10.1.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.23.0/24 dst-address=10.1.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.24.0/24 dst-address=10.1.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.50.0/24 dst-address=10.1.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.2.10.0/24 dst-address=10.1.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.2.24.0/24 dst-address=10.1.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.2.50.0/24 dst-address=10.1.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.3.10.0/24 dst-address=10.1.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.3.24.0/24 dst-address=10.1.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.3.50.0/24 dst-address=10.1.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.10.0/24 dst-address=10.2.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.20.0/24 dst-address=10.2.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.21.0/24 dst-address=10.2.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.22.0/24 dst-address=10.2.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.23.0/24 dst-address=10.2.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.24.0/24 dst-address=10.2.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.50.0/24 dst-address=10.2.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.2.10.0/24 dst-address=10.2.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.2.24.0/24 dst-address=10.2.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.2.50.0/24 dst-address=10.2.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.3.10.0/24 dst-address=10.2.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.3.24.0/24 dst-address=10.2.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.3.50.0/24 dst-address=10.2.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.10.0/24 dst-address=10.3.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.20.0/24 dst-address=10.3.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.21.0/24 dst-address=10.3.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.22.0/24 dst-address=10.3.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.23.0/24 dst-address=10.3.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.24.0/24 dst-address=10.3.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.50.0/24 dst-address=10.3.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.2.10.0/24 dst-address=10.3.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.2.24.0/24 dst-address=10.3.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.2.50.0/24 dst-address=10.3.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.3.10.0/24 dst-address=10.3.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.3.24.0/24 dst-address=10.3.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.3.50.0/24 dst-address=10.3.56.0/24 protocol=tcp dst-port=631 action=accept comment="Authorized department to local IPP print service"
/ip firewall filter add chain=forward src-address=10.1.57.20 dst-address=10.1.57.0/24 protocol=tcp dst-port=8080 action=accept comment="HQ NVR pulls synthetic camera snapshots only"
/ip firewall filter add chain=forward src-address=10.1.57.20 dst-address=10.2.57.0/24 protocol=tcp dst-port=8080 action=accept comment="HQ NVR pulls synthetic camera snapshots only"
/ip firewall filter add chain=forward src-address=10.1.57.20 dst-address=10.3.57.0/24 protocol=tcp dst-port=8080 action=accept comment="HQ NVR pulls synthetic camera snapshots only"
/ip firewall filter add chain=forward src-address=10.1.99.0/24 dst-address=10.1.99.20 protocol=udp dst-port=514 action=accept comment="Network equipment syslog"
/ip firewall filter add chain=forward src-address=10.2.99.0/24 dst-address=10.1.99.20 protocol=udp dst-port=514 action=accept comment="Network equipment syslog"
/ip firewall filter add chain=forward src-address=10.3.99.0/24 dst-address=10.1.99.20 protocol=udp dst-port=514 action=accept comment="Network equipment syslog"
/ip firewall filter add chain=forward src-address=10.1.98.0/24 dst-address=10.1.99.20 protocol=udp dst-port=514 action=accept comment="Dedicated security-zone switch management logs"
/ip firewall filter add chain=forward src-address=203.0.113.5 dst-address=10.1.99.20 protocol=udp dst-port=514 action=accept comment="Local edge syslog from documented transit address"
/ip firewall nat add chain=dstnat in-interface=ether1 protocol=tcp dst-port=443 action=dst-nat to-addresses=10.1.80.10 to-ports=443 comment="Only public HTTPS fixture"
/ip firewall filter add chain=forward src-address=0.0.0.0/0 dst-address=10.1.80.10 in-interface=ether1 protocol=tcp dst-port=443 action=accept comment="Published HTTPS only"
/ip firewall filter add chain=forward dst-address=10.0.0.0/8 action=drop comment="Internal default deny; no cleartext fallback"
/ip firewall filter add chain=forward in-interface=vlan50 out-interface-list=WAN action=drop comment="Restricted zone has no general WAN access"
/ip firewall filter add chain=forward in-interface=vlan57 out-interface-list=WAN action=drop comment="Restricted zone has no general WAN access"
/ip firewall filter add chain=forward in-interface=vlan60 out-interface-list=WAN action=drop comment="Restricted zone has no general WAN access"
/ip firewall filter add chain=forward in-interface=vlan80 out-interface-list=WAN action=drop comment="Restricted zone has no general WAN access"
/ip firewall filter add chain=forward in-interface-list=LAN out-interface-list=WAN action=accept comment="Permitted zones to simulated WAN"
/ip firewall filter add chain=forward action=drop comment="FORWARD default deny"
/ip firewall nat add chain=srcnat src-address=10.1.99.0/24 dst-address=203.0.113.5 action=accept comment="Routed management to own edge"
/ip firewall nat add chain=srcnat out-interface-list=WAN action=masquerade
/system logging action add name=cvremote target=remote remote=10.1.99.20 remote-port=514 src-address=10.1.99.1
/system logging add topics=warning action=cvremote
/system logging add topics=error action=cvremote
/system logging add topics=info action=cvremote
