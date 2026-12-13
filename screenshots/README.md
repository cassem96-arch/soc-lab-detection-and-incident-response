# Lab Screenshots

This folder is **intentionally empty of images**. This repository is a ready-to-deploy lab and detection kit; it does not include captures because the lab has not been run and recorded here. Add your own screenshots after you build the lab.

## Suggested captures (use these file names)

| File | What to capture |
|---|---|
| `01_virtualbox_network.png` | VirtualBox host-only network and the two VMs |
| `02_forwarder_connected.png` | `splunk list forward-server` showing the indexer as Active |
| `03_telemetry_health.png` | Search results for `index=sysmon \| stats count BY EventCode` |
| `04_detection_<name>.png` | Each detection's search or triggered alert, **with the timestamp visible** |
| `05_dashboard.png` | The SOC Lab Overview dashboard |
| `06_incident_report.png` | First page of your filled-in incident report |

## Rules

- Only capture your own lab. Redact real usernames, public IPs, hostnames and license keys.
- Do not edit screenshots or timestamps. If a detection did not fire, say so in the report and show the troubleshooting.
