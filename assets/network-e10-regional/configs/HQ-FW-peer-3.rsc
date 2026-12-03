# SECOND STAGE on HQ-FW: public key from site 3, never private key.
# :global PeerKey3 "OTHER_SITE_PUBLIC_KEY"
:global PeerKey3
:if ([:len $PeerKey3] != 44) do={ :error "Set PeerKey3 to the OTHER site public key first" }
/interface wireguard peers add interface=wg-sites public-key=$PeerKey3 allowed-address=10.254.0.3/32,10.3.0.0/16 endpoint-address=203.0.113.14 endpoint-port=51820 persistent-keepalive=25s
/ip route add dst-address=10.3.0.0/16 gateway=wg-sites
/ip route add blackhole dst-address=10.3.0.0/16 distance=254
