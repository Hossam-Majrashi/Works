# RouterOS 7.20.4 — fresh CHR only; apply ONCE using serial Console.
# Before pasting: :global LabPassword "YOUR_OWN_16+_CHAR_PASSWORD"
:global LabPassword
:if ([:len $LabPassword] < 16) do={ :error "Set LabPassword (16+ characters) first" }
/system identity set name=BR2-EDGE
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
/ip address add address=192.0.2.14/30 interface=ether1
/ip address add address=203.0.113.13/30 interface=ether2
/ip route add dst-address=0.0.0.0/0 gateway=192.0.2.13
/ip route add dst-address=10.3.0.0/16 gateway=203.0.113.14
/ip route add dst-address=10.1.99.20/32 gateway=203.0.113.14
/ip service set ssh disabled=no address=10.3.99.0/24
/ip firewall filter add chain=input connection-state=established,related action=accept
/ip firewall filter add chain=input connection-state=invalid action=drop
/ip firewall filter add chain=input src-address=10.3.99.0/24 protocol=tcp dst-port=22 action=accept
/ip firewall filter add chain=input protocol=icmp action=accept
/ip firewall filter add chain=input action=drop
/ip firewall filter add chain=forward connection-state=invalid action=drop
/ip firewall filter add chain=forward src-address=10.3.0.0/16 action=drop comment="No private cleartext site traffic through ISP"
/system logging action add name=cvremote target=remote remote=10.1.99.20 remote-port=514
/system logging add topics=warning action=cvremote
/system logging add topics=error action=cvremote
/system logging add topics=info action=cvremote
