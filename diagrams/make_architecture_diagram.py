
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(20, 7.2), dpi=100)
ax.set_xlim(0, 100); ax.set_ylim(0, 36); ax.axis("off")

ax.text(50, 34, "SOC Lab Architecture: Telemetry, Detection and Incident Response",
        ha="center", va="center", fontsize=22, fontweight="bold", color="#1f2933")

# container for the VirtualBox portion
ax.add_patch(FancyBboxPatch((0.8, 6.0), 59.4, 23.2, boxstyle="round,pad=0.2,rounding_size=1.0",
             fc="#f5f7fa", ec="#7b8794", lw=2, ls="--"))
ax.text(1.8, 27.8, "VirtualBox host (isolated lab, no production systems)", fontsize=13, color="#52606d", va="center")

boxes = [
  (2.0,  "1. Lab Network", "#e3f2fd", "#1565c0",
   ["VirtualBox Host-Only network", "(optionally NAT for updates)", "192.168.56.0/24", "Splunk VM:  .30", "Windows VM: .20"]),
  (22.0, "2. Windows Endpoint", "#fff8e1", "#ef6c00",
   ["Windows Security events", "(4624 / 4625 / 4688)", "Sysmon (Event IDs 1, 3)", "Splunk Universal Forwarder", "-> TCP 9997"]),
  (42.0, "3. Splunk SIEM", "#e8f5e9", "#2e7d32",
   ["Indexer + Search Head", "Indexes: wineventlog,", "sysmon | Recv: 9997/tcp", "Web UI: 8000/tcp", "Add-ons: Windows, Sysmon"]),
  (62.0, "4. Detections", "#f3e5f5", "#6a1b9a",
   ["SPL + Sigma rules", "T1046 Network recon", "T1110 Logon spike", "T1059 Shell + egress", "Alert dashboard"]),
  (81.0, "5. Incident Response", "#ffebee", "#c62828",
   ["Triage (Tier 1)", "Investigate / scope (Tier 2)", "Contain, eradicate, recover", "Incident report", "Lessons learned"]),
]
w, h, y0 = 17.0, 17.0, 9.0
for x, title, fc, ec, lines in boxes:
    bw = w if x < 80 else 17.5
    ax.add_patch(FancyBboxPatch((x, y0), bw, h, boxstyle="round,pad=0.2,rounding_size=1.0", fc=fc, ec=ec, lw=2.5))
    ax.text(x + bw/2, y0 + h - 2.2, title, ha="center", va="center", fontsize=15, fontweight="bold", color=ec)
    for i, t in enumerate(lines):
        ax.text(x + bw/2, y0 + h - 5.6 - i*2.3, t, ha="center", va="center", fontsize=11.5, color="#1f2933")

def arrow(x1, x2, label):
    ax.add_patch(FancyArrowPatch((x1, y0 + h/2), (x2, y0 + h/2), arrowstyle="-|>", mutation_scale=28, lw=3, color="#323f4b"))
    ax.text((x1+x2)/2, y0 + h/2 + 1.6, label, ha="center", va="bottom", fontsize=11, color="#323f4b", style="italic")

arrow(19.4, 21.6, "")
arrow(39.4, 41.6, "")
arrow(59.4, 61.6, "")
arrow(79.4, 80.6, "")

ax.text(50, 3.2, "Telemetry flows left to right. All activity is confined to VMs owned by the lab operator. "
        "Replace screenshots/ with your own captures.", ha="center", va="center", fontsize=12, color="#52606d")
fig.savefig("diagrams/soc_lab_architecture.png", bbox_inches="tight", facecolor="white")
