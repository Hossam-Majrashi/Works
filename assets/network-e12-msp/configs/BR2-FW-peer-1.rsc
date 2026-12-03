# SECOND STAGE on BR2-FW: public key from site 1, never private key.
# :global PeerKey1 "OTHER_SITE_PUBLIC_KEY"
:global PeerKey1
:if ([:len $PeerKey1] != 44) do={ :error "Set PeerKey1 to the OTHER site public key first" }
/interface wireguard peers add interface=wg-sites public-key=$PeerKey1 allowed-address=10.254.0.1/32,10.1.0.0/16 endpoint-address=203.0.113.6 endpoint-port=51820 persistent-keepalive=25s
/ip route add dst-address=10.1.0.0/16 gateway=wg-sites
/ip route add blackhole dst-address=10.1.0.0/16 distance=254
