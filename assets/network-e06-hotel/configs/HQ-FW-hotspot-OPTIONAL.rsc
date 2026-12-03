# Optional stage after base acceptance. Not applied by default. RouterOS device-mode/licensing may block HotSpot.
:global LabPassword
:if ([:len $LabPassword] < 16) do={ :error "Set LabPassword first" }
/ip hotspot profile add name=guest-profile hotspot-address=10.1.30.1 dns-name=login.guest.test login-by=http-chap
/ip hotspot add name=guest-portal interface=vlan30 address-pool=pool30 profile=guest-profile disabled=no
/ip hotspot user add name=guest-lab password=$LabPassword server=guest-portal
# Isolated demonstration only. No production TLS certificate, vouchers or wireless client isolation are claimed.
