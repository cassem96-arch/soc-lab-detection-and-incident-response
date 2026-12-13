# Lab Setup & Telemetry Guide

A defensive, step-by-step build of the telemetry pipeline: **Windows endpoint -> Sysmon + Security log -> Splunk Universal Forwarder -> Splunk**. Everything here runs on VMs you own, on an isolated network.

> **Status:** these steps are written from standard vendor procedures and have **not been recorded as executed** in this repository. Adjust version numbers and field names to what you actually install, and capture your own screenshots (see [../screenshots/README.md](../screenshots/README.md)).

## 0. What you need

| Item | Notes |
|---|---|
| Host PC | 16 GB RAM recommended, ~100 GB free disk, VirtualBox 7.x |
| Windows VM (endpoint) | Windows 10/11 evaluation or licensed copy, 4 GB RAM, 2 vCPU |
| Splunk VM (SIEM) | Ubuntu Server LTS, 4 GB RAM, 2 vCPU, ~40 GB disk |
| Splunk Enterprise | Free download (needs a splunk.com account). Free/trial license is enough for lab volumes |
| Splunk Add-ons (Splunkbase) | **Splunk Add-on for Microsoft Windows** and **Splunk Add-on for Sysmon** |
| Sysmon | Microsoft Sysinternals, download from learn.microsoft.com/sysinternals |
| Splunk Universal Forwarder | Windows 64-bit MSI from splunk.com |

## 1. VirtualBox networking (isolated)

Goal: the VMs can talk to each other and to the host, and **cannot** reach your home LAN or other machines.

1. VirtualBox > **File > Tools > Network Manager** > **Host-only Networks** > **Create**. Use IPv4 `192.168.56.1/24` and **disable the DHCP server** (you will use static IPs).
   - On VirtualBox 6.x the menu is **File > Host Network Manager**.
2. For **each** VM: **Settings > Network > Adapter 1 > Attached to: Host-only Adapter**, choose the network from step 1.
3. Need Internet for installs/updates? Temporarily enable **Adapter 2 = NAT**, install what you need, then **disable Adapter 2** again.
4. Assign static addresses (these match the architecture diagram):

| VM | Address | Role |
|---|---|---|
| Splunk VM | `192.168.56.30/24` | Indexer + search head |
| Windows VM | `192.168.56.20/24` | Monitored endpoint |

On the Ubuntu Splunk VM, set the static IP in `/etc/netplan/` (`addresses: [192.168.56.30/24]`), then `sudo netplan apply`. On Windows, set the IPv4 properties of the host-only adapter manually.

5. Verify: from Windows, `ping 192.168.56.30` succeeds; the VMs have no route to your home network.
6. Take a VirtualBox **snapshot** of each VM now ("clean-baseline") so you can roll back after testing.

## 2. Splunk server (Ubuntu VM)

1. Install Splunk Enterprise from the `.deb` you downloaded and start it:
   ```bash
   sudo dpkg -i splunk-<version>-linux-amd64.deb
   sudo /opt/splunk/bin/splunk start --accept-license
   sudo /opt/splunk/bin/splunk enable boot-start
   ```
2. Open the web UI at `http://192.168.56.30:8000` from the host browser and sign in.
3. **Settings > Forwarding and receiving > Configure receiving > New Receiving Port: `9997`**.
4. Create the two indexes: **Settings > Indexes > New Index** named `wineventlog` and `sysmon` (or copy [../configs/splunk/indexes.conf](../configs/splunk/indexes.conf)).
5. **Apps > Manage Apps > Install app from file**: upload the **Splunk Add-on for Microsoft Windows** and **Splunk Add-on for Sysmon**; restart when prompted.
6. Allow the receiving port if a firewall is enabled: `sudo ufw allow from 192.168.56.0/24 to any port 9997 proto tcp` and port 8000 likewise.

## 3. Windows endpoint: audit policy

Open **PowerShell as Administrator** on the Windows VM.

```powershell
# Logon / logoff and failed logons (Event IDs 4624, 4625, 4634)
auditpol /set /subcategory:"Logon" /success:enable /failure:enable
auditpol /set /subcategory:"Logoff" /success:enable
auditpol /set /subcategory:"Account Lockout" /failure:enable

# Process creation (Event ID 4688) with full command line
auditpol /set /subcategory:"Process Creation" /success:enable
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\Audit" /v ProcessCreationIncludeCmdLine_Enabled /t REG_DWORD /d 1 /f

# Verify
auditpol /get /category:"Logon/Logoff","Detailed Tracking"
```

Also raise the Security log size so events are not overwritten before they are forwarded: **Event Viewer > Windows Logs > Security > Properties > Maximum log size: 256000 KB**.

## 4. Windows endpoint: Sysmon

1. Extract Sysmon to `C:\Tools\Sysmon\` and copy [../configs/sysmon/sysmon-lab-config.xml](../configs/sysmon/sysmon-lab-config.xml) next to it.
2. Install with the lab config:
   ```powershell
   cd C:\Tools\Sysmon
   .\Sysmon64.exe -accepteula -i sysmon-lab-config.xml
   ```
3. Confirm events appear: **Event Viewer > Applications and Services Logs > Microsoft > Windows > Sysmon > Operational**. You should see Event ID **1** (process create) and **3** (network connection).
4. To change the config later: `.\Sysmon64.exe -c sysmon-lab-config.xml`.

The bundled config logs everything (except Splunk's own activity), which is right for a lab but too noisy for production. See the comments in the file.

## 5. Windows endpoint: Splunk Universal Forwarder

1. Install silently, pointing at the Splunk VM (run as Administrator; use your real MSI file name):
   ```powershell
   msiexec.exe /i splunkforwarder-<version>-x64-release.msi RECEIVING_INDEXER="192.168.56.30:9997" AGREETOLICENSE=Yes /quiet
   ```
2. Copy [../configs/splunk/inputs.conf](../configs/splunk/inputs.conf) to `C:\Program Files\SplunkUniversalForwarder\etc\system\local\inputs.conf` (merge if the installer already created one).
3. Restart the forwarder: `Restart-Service SplunkForwarder`
4. Check the forwarder is connected: `& "C:\Program Files\SplunkUniversalForwarder\bin\splunk.exe" list forward-server` should list `192.168.56.30:9997` as **Active**.

The inputs file contains these two stanzas (excerpt):

```ini
[WinEventLog://Security]
index = wineventlog
renderXml = false

[WinEventLog://Microsoft-Windows-Sysmon/Operational]
index = sysmon
renderXml = true
sourcetype = XmlWinEventLog
source = XmlWinEventLog:Microsoft-Windows-Sysmon/Operational
```

## 6. Validate the telemetry (before relying on any detection)

Run these in Splunk **Search & Reporting** (time range: last 15 minutes):

```spl
index=wineventlog | stats count BY EventCode
index=sysmon      | stats count BY EventCode
index=sysmon EventCode=3 | table _time Computer Image SourceIp SourcePort DestinationIp DestinationPort Initiated | head 20
```

Expected: Security Event IDs such as 4624/4688 and Sysmon Event IDs 1 and 3. If a field in the detections is empty (for example `Initiated` or `Logon_Type`), open one raw event, find the real field name for your add-on version, and adjust the rule. Take a screenshot of the healthy result for your portfolio.

## 7. Load the detections

1. In **Search & Reporting**, paste each file from [../detections/splunk/](../detections/splunk/) (the leading comment block is a Splunk-supported triple-backtick comment).
2. Run it over your data; for a quiet endpoint it should return zero rows. That is the expected baseline.
3. **Save As > Alert**: scheduled, run every 5 minutes, trigger when number of results > 0, severity as noted in each file, action "Add to Triggered Alerts".
4. Optional: import [../dashboards/soc_lab_overview.xml](../dashboards/soc_lab_overview.xml) as a Classic dashboard.
5. Convert the Sigma rules for other SIEMs with sigma-cli or pySigma, for example: `sigma convert -t splunk -p splunk_windows detections/sigma/` (check the pipeline name for your version).

## 8. Exercising the detections safely

This repository intentionally ships **no attack tooling or commands**. To check that a rule works, generate your own benign or lab-only test activity from VMs you own and on the isolated network, and confirm the matching events reach Splunk. Always keep the lab isolated (step 1) and record what you did and when, so your timeline in the incident report is accurate. Never direct activity at systems you do not own.

## 9. Housekeeping

- Snapshot the VMs after setup and before each test.
- Watch the license volume (Splunk > Settings > Licensing) if you widen the Security log whitelist.
- Do not publish real hostnames, usernames, public IPs or license keys in screenshots; redact them.
