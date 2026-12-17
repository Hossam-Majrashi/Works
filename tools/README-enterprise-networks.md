# Business-network simulations — business-v3 office equipment

Thirteen displayed GNS3 network projects: twelve distinct business scenarios and the user's fully reconstructed two-building OSPF lab (project 13), shown **largest first**, without the long collection introduction. The fundamentals section and its index script were removed from the portfolio; its source assets and private workspaces remain preserved. These are not employment or customer-project claims. The first ten business scenarios were redesigned; legal-office and MSP scenarios are new. Previous public sources/evidence and configured private workspaces are retained separately.

## Display ranks versus stable source IDs

The CV cards and dialogs are numbered **1–12 in descending business-scenario order**: MSP (220 nodes) is display 1, through the small office (46 nodes) at display 12. The user's two-building GNS3/OSPF lab stays **13, last**. `display_number()` and `data-network-display-number` handle presentation only. Original source IDs, manifest `number`, downloads, images, evidence and private launcher choices remain unchanged; the display rank is not a renamed GNS3 workspace. No topology/config rebuild is needed for renumbering.

## Scenarios and real device roles

Counts: **46, 59, 75, 88, 99, 106, 127, 143, 159, 188, 199, 220** total nodes (**1,509**), including ISP fixtures, CHR appliances, Ubuntu guests and VPCS. Each has connected, port-assigned links and at most 16 hosts plus an uplink per access switch.

Consulting, three-floor engineering, retail, warehouse, clinics, hotel, customer contact center, factory, e-commerce/DMZ, contracting headquarters/two branches, legal office and MSP/two isolated customer sites use different business requirements and physical layouts. Floor distribution, warehouse aggregation, wings/aisles and separate firewall ether3 attachments for hotel guests, OT or DMZ are not interchangeable decorations.

Finance, Accounting, HR, Executive, Customer Service and IT have separate department inventories/VLANs; printers and voice are additional services. Access-switch management uses a reserved range below the DHCP pool and does not collide with NMS/JUMP addresses.

- **Physical office placement:** **117 phones, 47 printers, 47 cameras and 12 NVR collectors across 23 sites**. Office phones and printers share departmental access switches on separate untagged/PVID ports, with actual service VLAN60/56; cameras use VLAN57. Existing workstation counts were preserved, not replaced to fit extra equipment into old totals. Per-project `EQUIPMENT.md` documents placement, VLAN, IP and extension.
- **Cameras:** separate Linux guests serve synthetic JPEG/MJPEG on TCP/8080. HQ NVR polls snapshots and serves status on TCP/8081 for HQ IT. Host nftables protects same-VLAN services; camera VLAN has no general WAN access. No real people, physical cameras, PoE, RTSP/ONVIF or production video-recording claim.
- **Printing:** Ubuntu CUPS/IPP queues OFFICE or LABELS accept synthetic jobs deliberately held in spool for inspection. This is not completed paper output. Raw queues are a lab compatibility fixture, not a production driver recommendation.
- **Phones:** dedicated Ubuntu SIPp authenticated registration fixtures, with phone symbols; not VPCS renamed as phones and not evidence of audible calls, MOS or QoS.
- **Files:** local authenticated Samba shares, including separate derived Finance/HR account credentials kept only inside private guests.
- **Endpoints:** VPCS demonstrates IP connectivity, not Windows applications, medical equipment or physical scanner/camera behavior.
- **Network (projects 1–12):** MikroTik CHR / RouterOS 7, Ubuntu/QEMU and VPCS. No Cisco in these twelve. Stateful L3/L4 filtering is not NGFW/IPS; core/distribution/access are L2, firewalls route departments.

## Project 13 — full GNS3 reconstruction of the user's topology

`assets/network-e13-campus-ospf/` now contains a real `.gns3` project, four RouterOS RSC files and eight VPCS configurations, not a PKT attachment. Two CHR routers, two CHR L2/VLAN-filtering switches and eight VPCS reproduce the two-building design with the original IPv4 subnets, VLANs 10/20/30/40 and OSPFv2 Area 0. Switches have **26 actual QEMU NICs** to retain original access-port numbering: ether1–24 correspond to fa0/1–24, ether25 to the router trunk and ether26 to the second uplink. Router ether1 is the VLAN trunk; ether2 is the routed transit. PC1's address remains an explicit reconstruction assumption.

`campus_ospf_project.py` builds these clean portable sources. `prepare-campus-project.py` makes a new private workspace, refuses existing/public destinations and keeps the random admin password outside the site. Short IOS passwords, Telnet and IOS syntax are **not** applied to CHR. `CISCO-MAPPING.md` explains the platform correspondence. `/27` has 30 usable addresses including the gateway (29 PCs); `/26` leaves 61 PCs after one gateway. All VLANs may route to each other; input protection is not a forward isolation policy. No Cisco application or firmware is included.

Project 13 has its own source-bound runtime evidence: all 56 directed PC-to-PC paths, the same-target transit interruption/restoration check, and the full 56-path matrix again after shutdown/reopening. The screenshot is from the actual unchanged GNS3 application after those checks, with all twelve nodes rendered and stopped. Consult `verification.json` for the exact recorded scope; `passed:false` does not imply production certification. The 12 business-equipment suites keep their original scope; `tests/campus-ospf.test.py` separately validates the reconstructed lab. Failed CLI/harness attempts and their private working disks are retained, not converted into passes.

Private launcher choices are **1–13**. The configured local GNS3 workspace is `~/GNS3/projects/enterprise-labs-v3/e13-campus-ospf/`; do not apply RSC files again when its matching `.configured` marker exists. Packet Tracer materials and the previous presentation are preserved privately under `validation/before-project-13-gns3/` and the earlier `~/PacketTracer/projects/e13-campus-ospf/`, but are not the current project or its runtime evidence.

## Source layout

- `enterprise_specs.py`: scenarios, roles, department names, references and limits.
- `enterprise_equipment.py`: explicit department placement, independent ports, unique phone addresses/extensions and per-site printer/camera inventories.
- `enterprise_video.py`: synthetic camera and NVR snapshot services using Python's standard library.
- `enterprise_layout.py`: departmental allocation, floor/zone distribution and different GNS3 layouts.
- `enterprise_services.py`: nftables, DNS/NTP, Samba, HTTPS fixtures, Syslog, Prometheus, CUPS, Asterisk/SIPp and synthetic read-only Modbus.
- `build-enterprise-projects.py`: connected topologies, configs, policy matrices, packet walks, guides, expected acceptance plans, ZIPs and cards.
- `prepare-enterprise-project.py`: verified official Ubuntu base and private per-host cloud-init media; refuses public or existing destinations.
- `network_documents.py`: structured explanatory document blocks, separate from executable CLI.
- `build-network-locales.py`: local dictionaries for all **48 site languages**, using public explanatory text at build time only. Machine translations need human review; code, CLI and identifiers remain unchanged. Browsers never contact a translation provider.
- `network-guide.html/js/css`: language-aware implementation, references/design decisions, troubleshooting/handover, packet-walk and command readers.
- `network-i18n.js`: scoped card/dialog/reader localization, direction and language-preserving links.
- `assets/network-eXX-.../`: clean public sources directly under assets.
- `assets/enterprise-networks/`: manifest, research digest, sanitized GNS3 evidence and thirteen ZIPs.
- `enterprise-data.js`: lightweight index; larger project detail is fetched lazily and cached.

## Build and checks

From the parent of `site/`:

```bash
# Fundamentals rebuilds preserve source assets but do not display legacy cards by default.
PYTHONDONTWRITEBYTECODE=1 python3 site/tools/build-enterprise-projects.py
python3 site/tools/build-network-locales.py
# Only when explanatory source text changes; network access, public text only:
python3 site/tools/build-network-locales.py --translate
python3 site/tests/enterprise-networks.test.py
python3 site/tests/campus-ospf.test.py
python3 site/tests/network-projects.test.py
node --check site/network-projects.js
node --check site/network-i18n.js
node --check site/network-guide.js
NODE_PATH=/tmp/cv-browser/node_modules node site/tests/enterprise-networks.browser.cjs
NODE_PATH=/tmp/cv-browser/node_modules node site/tests/network-projects.browser.cjs
NODE_PATH=/tmp/cv-browser/node_modules node site/tests/network-localization.browser.cjs
git -C site diff --check
```

Browser checks expect the static server at `127.0.0.1:8765`. Without JavaScript, cards retain normal text-guide, Markdown and ZIP links. JavaScript upgrades guide links to the selected-language reader. CLI copy data remains separate from translated explanatory text.

## Evidence boundaries

- These revised networks **have not completed routed functional/network acceptance**. Do not transfer the previous revision's **194 checks / 583 VPCS observations**, or the preserved fundamentals' **51 checks**, to business-v3.
- Local Ubuntu component checks, where provided, are explicitly separate from network acceptance. Loading Asterisk endpoints does not prove SIPp registration or audio; accepting held IPP jobs does not prove physical printing.
- Runtime records are accepted only for matching `sourceSha256`. Full `passed: false` is retained. Blank results templates are not successful results.
- For projects 1–12, exactly one actual GNS3 image is selected per project. `capture.json` checks source hash, complete rendered node count, nonempty scene and stopped devices. Captures prove the prepared design opened, **not RouterOS configuration application or traffic**. A labeled SVG fallback is used only if qualifying evidence is absent.
- CHR free-license throughput, simulated applications, identity/RBAC, client isolation, WAN security, restore/RPO/RTO, HA and production performance limits remain explicit in each project.

## Private operation

Default private root: `~/GNS3/projects/enterprise-labs-v3/`; Ubuntu base: `enterprise-ubuntu24-business-v2.qcow2`. Existing earlier roots/disks are not replaced. `.prepared-source` means prepared source only, not configured or accepted networking.

Open one project at a time using the private `start-labs.sh 1` through `13`. It does not start devices. Apply the documented CHR configuration once, exchange only WireGuard public keys, boot Linux/VPCS and carry out the project's acceptance plan. Largest guest allocation is approximately **34.2 GiB**, with approximately **48 GiB host RAM** recommended, not a measured performance guarantee.

Keep passwords, configured disks, seed ISOs, private VPN keys and raw logs outside the site. Shut Linux down gracefully, wait for emulators to terminate and back up the whole stopped workspace with its backing-image dependency. GNS3 source at `/home/hossam/gns3-gui` is unchanged.
