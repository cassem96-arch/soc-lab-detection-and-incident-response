# SOC Lab: Detection Engineering & Incident Response Kit

Defensive SOC home-lab kit: VirtualBox telemetry architecture, Splunk SPL and Sigma detection rules mapped to MITRE ATT&CK, and a SOC incident report template.

> **Status: ready-to-deploy kit, not an executed lab write-up.** This repository contains the architecture, configs, detection rules, dashboard and report template needed to build the lab. It does **not** claim that a VirtualBox lab has been run, and it contains **no Splunk screenshots, alert timestamps or findings**. The [`screenshots/`](screenshots/README.md) folder is prepared for captures from the owner's own lab. For a lab where detections were already exercised and recorded, see [Home-Lab-SOC-Splunk-Detection-Rules-](https://github.com/cassem96-arch/Home-Lab-SOC-Splunk-Detection-Rules-).

## Goal

Give a SOC analyst a clean, reproducible starting point for **telemetry ingestion, detection engineering, alert triage and incident documentation**:

1. Collect Windows Security events and Sysmon telemetry into Splunk from an isolated VirtualBox lab.
2. Detect three behaviours with Splunk SPL and vendor-neutral Sigma rules.
3. Triage the alerts and write them up in a professional incident report.

This is strictly defensive. The repo contains **no exploit code, attack-tool commands or payloads**. Use it only on systems you own.

## Architecture

![SOC lab architecture](diagrams/soc_lab_architecture.png)

```mermaid
flowchart LR
    subgraph VB["VirtualBox host (isolated lab)"]
        N["Lab network<br/>Host-Only (+ optional NAT)<br/>192.168.56.0/24"]
        W["Windows endpoint<br/>Security events + Sysmon<br/>Splunk Universal Forwarder"]
        S["Splunk SIEM<br/>Indexer + Search Head"]
    end
    D["Detection rules (SPL + Sigma)<br/>+ Alert dashboard"]
    R["Incident response<br/>report"]
    N --> W -->|"TCP 9997"| S --> D --> R
```

| Component | Address | Purpose |
|---|---|---|
| Splunk VM (Ubuntu) | `192.168.56.30` | Receives on 9997, web UI on 8000, indexes `wineventlog` and `sysmon` |
| Windows VM | `192.168.56.20` | Generates Security (4624, 4625, 4688) and Sysmon (1, 3) telemetry |
| Network | Host-Only `192.168.56.0/24` | Isolated; NAT enabled only temporarily for installs |

## Method

1. **Build the isolated lab** and the telemetry pipeline following [docs/LAB_SETUP.md](docs/LAB_SETUP.md): host-only networking, Windows audit policy, Sysmon with [a lab config](configs/sysmon/sysmon-lab-config.xml), Universal Forwarder [inputs.conf](configs/splunk/inputs.conf).
2. **Validate the data** with the health searches in the setup guide before trusting any rule.
3. **Deploy the detections** from [detections/splunk/](detections/splunk/) as scheduled alerts; use [detections/sigma/](detections/sigma/) to port them to other SIEMs.
4. **Triage and report** alerts with the workflow below and [reports/INCIDENT_REPORT_TEMPLATE.md](reports/INCIDENT_REPORT_TEMPLATE.md).

## Detection Coverage

| # | Detection | MITRE ATT&CK | Data source | Logic | Splunk SPL | Sigma |
|---|---|---|---|---|---|---|
| 1 | Network reconnaissance (port probing) | [T1046](https://attack.mitre.org/techniques/T1046/) Network Service Discovery | Sysmon Event ID 3 (inbound) | One source IP touching >= 15 unique local ports in 1 minute | [`01_network_recon_detection.spl`](detections/splunk/01_network_recon_detection.spl) | [`01_network_recon_detection.yml`](detections/sigma/01_network_recon_detection.yml) |
| 2 | Failed logon spike then success | [T1110](https://attack.mitre.org/techniques/T1110/) Brute Force | Security Event IDs 4625, 4624 | >= 5 failed network/RDP logons for an account from one source, followed by a success | [`02_failed_logon_spike_detection.spl`](detections/splunk/02_failed_logon_spike_detection.spl) | [`02_failed_logon_spike_detection.yml`](detections/sigma/02_failed_logon_spike_detection.yml) |
| 3 | Anomalous outbound shell | [T1059](https://attack.mitre.org/techniques/T1059/) Command and Scripting Interpreter | Sysmon Event IDs 1 and 3 | cmd/PowerShell connecting to a public IP; higher severity when spawned by Office, script hosts, WMI or web-server processes | [`03_anomalous_outbound_shell_detection.spl`](detections/splunk/03_anomalous_outbound_shell_detection.spl) | [`03_anomalous_outbound_shell_detection.yml`](detections/sigma/03_anomalous_outbound_shell_detection.yml) |

Thresholds are starting points. Tune them and allow-list known scanners, admin hosts and installers once you see your own baseline. The Sigma files use Sigma correlation rules (`value_count`, `event_count`, `temporal_ordered`); the YAML parses and converts with pySigma's Splunk backend, but it has not been validated against a live Splunk instance. Field names (for example `Logon_Type`, `Initiated`) depend on your add-on versions; the setup guide shows how to check them.

## Incident Response Workflow

```mermaid
flowchart TD
    A["Alert fires in Splunk"] --> B["Tier 1 triage: verify asset, account, source IP, related alerts"]
    B -->|"False positive / benign"| C["Document, tune rule, close"]
    B -->|"Suspicious"| D["Escalate to Tier 2: scope with searches, build timeline"]
    D --> E["Contain: isolate host, disable account, block indicators"]
    E --> F["Eradicate and recover: rebuild or restore, rotate credentials"]
    F --> G["Incident report + lessons learned"]
    G --> H["Improve detections and thresholds"]
    H --> A
```

| Stage | Analyst action | Artifact in this repo |
|---|---|---|
| Detect | Scheduled SPL alert triggers | [detections/splunk/](detections/splunk/) |
| Triage (Tier 1) | Validate asset, user, source; check allow-lists; decide | Triage checklist in the report template |
| Investigate (Tier 2) | Pivot on host/user/IP/ProcessGuid; build timeline | Timeline and IOC tables |
| Contain / Eradicate / Recover | Isolate, reset, block, rebuild, verify | Sections 6 and 7 of the template |
| Learn | Root cause, detection and process fixes | Section 9 of the template |

## How to Run

1. Clone the repo: `git clone https://github.com/cassem96-arch/soc-lab-detection-and-incident-response.git`
2. Follow [docs/LAB_SETUP.md](docs/LAB_SETUP.md) to build the VirtualBox lab.
3. Confirm telemetry in Splunk (setup guide, section 6).
4. Paste each `.spl` file into Splunk Search & Reporting, run it, then **Save As > Alert** (every 5 minutes, trigger when results > 0).
5. Optionally import [dashboards/soc_lab_overview.xml](dashboards/soc_lab_overview.xml).
6. Copy [reports/INCIDENT_REPORT_TEMPLATE.md](reports/INCIDENT_REPORT_TEMPLATE.md) for each alert you investigate.
7. Regenerate the diagram if you change it: `pip install matplotlib && python diagrams/make_architecture_diagram.py` (run from the repo root).

## Lab Screenshots

> **Placeholder: no captures yet.** Add screenshots from your own lab to [`screenshots/`](screenshots/README.md) and link them here. Keep the real timestamps visible and redact private details.

| Capture | Status |
|---|---|
| VirtualBox host-only network and VMs | _Pending lab build_ |
| Forwarder connected to Splunk | _Pending lab build_ |
| Telemetry health search (Sysmon + Security) | _Pending lab build_ |
| Detection 1: network recon alert | _Pending lab build_ |
| Detection 2: failed logon spike alert | _Pending lab build_ |
| Detection 3: anomalous outbound shell alert | _Pending lab build_ |
| Dashboard overview | _Pending lab build_ |
| Completed incident report | _Pending lab build_ |

## Repository Layout

```text
.
├── README.md
├── LICENSE
├── diagrams/            soc_lab_architecture.png + generator script
├── detections/
│   ├── splunk/          3 SPL detections
│   └── sigma/           3 Sigma rule files (base + correlation rules)
├── configs/
│   ├── sysmon/          lab Sysmon config
│   └── splunk/          inputs.conf, outputs.conf, indexes.conf
├── dashboards/          Splunk Classic dashboard (XML)
├── docs/LAB_SETUP.md    step-by-step lab and telemetry guide
├── reports/             incident report template
└── screenshots/         for your own lab captures
```

## Skills Demonstrated

Windows telemetry and Sysmon, Splunk SPL, Sigma detection-as-code, MITRE ATT&CK mapping, alert triage, incident documentation, lab network isolation.

## Safety

Lab use only, on systems you own and on an isolated network. This kit contains detections and documentation only.

## Author

Elliot Cassem, Nashville, TN. [LinkedIn](https://www.linkedin.com/in/elliot-cassem/) | [GitHub](https://github.com/cassem96-arch)
