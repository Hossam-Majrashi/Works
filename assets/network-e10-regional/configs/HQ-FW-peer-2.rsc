# SECOND STAGE on HQ-FW: public key from site 2, never private key.
# :global PeerKey2 "OTHER_SITE_PUBLIC_KEY"
:global PeerKey2
:if ([:len $PeerKey2] != 44) do={ :error "Set PeerKey2 to the OTHER site public key first" }
/interface wireguard peers add interface=wg-sites public-key=$PeerKey2 allowed-address=10.254.0.2/32,10.2.0.0/16 endpoint-address=203.0.113.10 endpoint-port=51820 persistent-keepalive=25s
/ip route add dst-address=10.2.0.0/16 gateway=wg-sites
/ip route add blackhole dst-address=10.2.0.0/16 distance=254
