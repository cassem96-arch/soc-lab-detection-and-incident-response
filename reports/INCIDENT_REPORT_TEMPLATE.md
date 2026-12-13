# Incident Report: {INC-YYYY-NNN} {short title}

> **Template.** Replace every `{...}` placeholder. Delete guidance lines in *italics* before sharing. Do not paste real credentials, personal data or customer data; redact or defang indicators.

| Field | Value |
|---|---|
| Incident ID | {INC-YYYY-NNN} |
| Report author / analyst tier | {name} / {Tier 1 or Tier 2} |
| Report date (include timezone) | {YYYY-MM-DD HH:MM TZ} |
| Status | {Open / Contained / Eradicated / Recovered / Closed} |
| Severity | {Low / Medium / High / Critical} |
| Detection source | {Splunk alert name, e.g. Failed Logon Spike then Success} |
| MITRE ATT&CK | {technique IDs, e.g. T1110, T1059} |
| Classification | {Lab exercise / Suspected / Confirmed incident} |
| TLP / handling | {TLP:CLEAR / GREEN / AMBER} |

## 1. Executive Summary

*3-5 sentences for a non-technical reader: what happened, what was affected, current status, business impact, and the single most important next step.*

{Summary}

## 2. Detection and Triage

| Item | Detail |
|---|---|
| Alert name / rule file | {e.g. detections/splunk/02_failed_logon_spike_detection.spl} |
| Alert time (with timezone) | {time} |
| First analyst to review | {name} |
| Triage verdict | {True positive / False positive / Benign true positive / Needs escalation} |
| Reason for verdict | {evidence} |
| Escalated to Tier 2? | {Yes/No, time, to whom} |

Triage checklist:

- [ ] Alert fired on the expected data source and time range
- [ ] Asset identified (hostname, owner, criticality)
- [ ] User/account identified and verified with its owner (helpdesk ticket, travel, password reset?)
- [ ] Source IP checked against allow-lists (scanners, admin hosts)
- [ ] Related alerts for the same host/user/IP in the last 24h reviewed
- [ ] Decision documented: close, monitor, or escalate

## 3. Timeline

*Use one timezone throughout and state it. Use only events you can support with log evidence. Keep the source for every row.*

| # | Time ({TZ}) | Event | Evidence / source (index, EventCode, query) |
|---|---|---|---|
| 1 | {time} | {first suspicious activity} | {Splunk search / event} |
| 2 | {time} | {alert fired} | {alert name} |
| 3 | {time} | {analyst triage started} | {ticket} |
| 4 | {time} | {containment action} | {action log} |
| 5 | {time} | {recovery complete} | {validation} |

## 4. Indicators of Compromise (IOCs)

*Defang URLs and IPs (for example hxxp://, 203[.]0[.]113[.]10).*

| Type | Indicator | Context / where seen | Confidence |
|---|---|---|---|
| IP address | {x[.]x[.]x[.]x} | {Sysmon EID 3, destination} | {Low/Med/High} |
| Domain | {example[.]test} | {DNS / proxy} | |
| File hash (SHA-256) | {hash} | {Sysmon EID 1 / file} | |
| Account | {username} | {4625/4624 events} | |
| Process / command line | {image + command line} | {Sysmon EID 1} | |
| Registry / scheduled task / service | {path or name} | | |

## 5. Scope and Impact

| Question | Answer |
|---|---|
| Hosts affected | {list} |
| Accounts affected | {list} |
| Data accessed or exfiltrated | {None observed / describe, with evidence} |
| Systems unavailable / downtime | {describe} |
| Attacker objective (assessed) | {e.g. credential access} |
| Business impact | {Low / Medium / High, and why} |
| Regulatory or notification duty | {None / assess with legal} |

*Describe how scope was determined (searches run, time range, hosts checked) and what could not be determined.*

## 6. Containment and Eradication

| Action | Owner | Time ({TZ}) | Result |
|---|---|---|---|
| Isolate host from network (VM: disconnect adapter) | {name} | | |
| Disable or reset affected account(s); revoke sessions | {name} | | |
| Block indicators (IP/domain/hash) at firewall or EDR | {name} | | |
| Remove persistence or malicious artefacts | {name} | | |
| Preserve evidence (VM snapshot, exported logs, hashes) | {name} | | |

*Note short-term containment (stop the spread) separately from eradication (remove the cause).*

## 7. Recovery

- [ ] Systems restored from known-good state or rebuilt
- [ ] Passwords/keys rotated; MFA confirmed
- [ ] Patches or configuration fixes applied
- [ ] Monitoring heightened for {period}; detections re-run to confirm no recurrence
- [ ] Business owner confirmed normal operation
- Recovery completed: {time and TZ}

## 8. Root Cause

{How did it happen? Which control failed or was missing?}

## 9. Lessons Learned

| What went well | What did not | Action item | Owner | Due |
|---|---|---|---|---|
| {e.g. alert fired within 5 minutes} | {e.g. no alert for X} | {e.g. add detection, tune threshold} | {name} | {date} |

Detection improvements to make: {rule changes, new data sources, thresholds, allow-lists}
Process improvements to make: {runbook, escalation path, communications}

## 10. Appendices

- A. Splunk searches used (paste the exact SPL)
- B. Screenshots (alert, event detail, dashboard), stored in `screenshots/`
- C. Evidence list (file names and SHA-256 hashes)
- D. References (MITRE ATT&CK technique pages, vendor advisories)

---

*Prepared by {name}. Reviewed by {name}. Distribution: {list}.*
