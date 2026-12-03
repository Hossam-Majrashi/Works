# SECOND STAGE: get the OTHER router public key with:
# /interface wireguard print detail
# Set this global in the current console; never paste a private key.
# :global PeerPublicKey "OTHER_ROUTER_PUBLIC_KEY"
:global PeerPublicKey
:if ([:len $PeerPublicKey] != 44) do={ :error "Set the other router public key first" }
/interface wireguard peers add interface=wg-branch public-key=$PeerPublicKey allowed-address=10.254.0.2/32,10.2.0.0/16 endpoint-address=198.51.100.2 endpoint-port=51820 persistent-keepalive=25s
/ip route add dst-address=10.2.0.0/16 gateway=wg-branch
/interface wireguard peers print detail
