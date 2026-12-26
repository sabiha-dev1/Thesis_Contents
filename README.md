# Trust-Aware Access Control for IPv6 Neighbor Discovery Using Machine Learning

Undergraduate thesis (CSE 4100, Project or Thesis with Seminar Part I)
Department of Computer Science and Engineering, Varendra University

![Status](https://img.shields.io/badge/Objective%201-Completed-2E7D4F)
![Status](https://img.shields.io/badge/Objective%202-Planned-A85F00)
![Python](https://img.shields.io/badge/Python-3.x-1F5FA8)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E)

---

## Overview

IPv6 hosts use the **Neighbor Discovery Protocol (NDP)** to find routers, resolve addresses and check reachability. NDP has no built-in authentication, so any host on the link can send forged Router Advertisements or Neighbor Advertisements. This enables man-in-the-middle attacks, traffic redirection, neighbor cache poisoning and denial of service.

Existing ML detectors only **flag** these attacks; they do not stop them. This project links detection to control. An ML detector scores each packet, the scores update a **per-node trust score**, and the trust score decides whether a node is **allowed**, **rate-limited** or **blocked**.

| Objective | Description | Status |
|---|---|---|
| **1. Testbed, Dataset and ML-Based Detection** | Build an isolated IPv6 testbed, generate a labelled NDP dataset, and train and compare ML detectors | ✅ Completed |
| **2. Trust-Based Access Control Prototype** | Per-node trust score, Allow / Rate-limit / Block policy, ip6tables / nftables enforcement, evaluation against baselines | 🔜 Planned |

---

## Repository Structure

```
Thesis_Contents/
├── Attack Codes/        Python + Scapy scripts that generate the NDP/ICMPv6 attacks (lab use only)
├── Captured Packets/    Wireshark .pcapng captures, one file per scenario
├── Datasets/            Extracted feature datasets (CSV) and the data dictionary
├── ML Detection/        Feature-extraction scripts and the model training notebook
├── results/             Result tables, confusion matrices, feature importance, saved best model
├── Screenshots/         Testbed, Wireshark and notebook screenshots
└── README.md
```

---

## Framework

```
 Objective 1 (completed)                                            Objective 2 (planned)
┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│ Testbed &    │──▶│ Packet       │──▶│ Feature      │──▶│ ML Detection │──▶│ Trust Engine │──▶│ Access Policy│
│ Traffic      │   │ Capture      │   │ Extraction   │   │ (attack      │   │ T(t+1)       │   │ & Enforcement│
│ (Kali VMs)   │   │ (Wireshark)  │   │ & Labelling  │   │ probability) │   │              │   │ (ip6tables)  │
└──────────────┘   └──────────────┘   └──────────────┘   └──────────────┘   └──────────────┘   └──────────────┘
```

**Planned trust update:** `T(t+1) = a · T(t) + (1 − a) · (1 − p)`, where `p` is the detector's attack probability and `a` is a smoothing factor. Extra penalties apply for IP-MAC binding violations.

| Trust score | Action |
|---|---|
| T ≥ 0.7 | Allow |
| 0.4 ≤ T < 0.7 | Rate-limit and monitor |
| T < 0.4 | Block NDP messages from the node |

---

## Testbed

- **Platform:** VMware Workstation, isolated host-only network (no external access)
- **Nodes:** two Kali Linux VMs
  - **VM 1:** attacker and normal-traffic sender (Python + Scapy scripts)
  - **VM 2:** victim, where traffic is captured with Wireshark
- **IPv6 prefix:** `fd42:100:1::/64` (unique local addresses)

### Scenarios captured

| Scenario | What it does |
|---|---|
| Normal | ICMPv6 echo traffic with the usual neighbor solicitation, advertisement and reachability messages |
| RA-Flood | Repeated Router Advertisements from the attacker |
| Rogue-RA | Router Advertisements from an unauthorized "router" with high preference |
| NS/NA Spoofing | Packets sent with a forged source address the attacker does not own |
| DDoS | ICMPv6 echo request flood from the attacker to the victim |

---

## Dataset

| Class | Packets |
|---|---|
| Normal | 1,157 |
| RA-Flood | 110 |
| Rogue-RA | 100 |
| NS/NA Spoofing | 100 |
| DDoS | 100 |
| **Total** | **1,567** |

Each captured packet is one row. The raw header fields are kept unchanged, and every row can be traced back to its frame in the original capture. The extractor adds:

- **NDP header features:** ICMPv6 type and code, hop limit, NA R/S/O flags, link-layer address options, RA flags, router lifetime, preference and prefix fields
- **Per-source behaviour features** over backward-looking 1 s and 5 s windows: packet rate, inter-arrival time, RA/RS/NS/NA counts, NS:NA ratio, target and destination entropy, distinct destinations, distinct source IPs per MAC
- **IP-MAC binding features:** new / match / mismatch against a link-wide binding table, MACs per IP, IPs per MAC

**Labels are packet-level.** A packet is labelled as an attack only if the attacker sent it as part of the attack. Background messages and victim responses inside attack captures stay labelled *Normal*. The file-level label is kept in `capture_label`.

| File | Contents |
|---|---|
| `NDP_Dataset_Full.csv` | All 91 columns, including addresses and timestamps (for tracing) |
| `NDP_Dataset_ML_Ready.csv` | Model input only: identity and leaky columns removed, categoricals one-hot encoded |
| `NDP_Dataset_Data_Dictionary.csv` | Every column, its meaning and whether it is used for training |

---

## Models and Evaluation

| Group | Models |
|---|---|
| Baseline | Majority class |
| Supervised | Logistic Regression, KNN, SVM (RBF), Naive Bayes, Decision Tree, Random Forest, XGBoost |
| Unsupervised (trained on normal traffic only) | Isolation Forest, One-Class SVM |
| Hybrid | Best supervised model OR best anomaly detector |

**Leakage-aware validation.** Neighbouring packets in a capture are nearly identical, so a random split would put near-copies in both training and test sets. We use **5-fold contiguous time-block cross-validation**: each capture is cut into 5 time blocks, and fold *k* tests on block *k* of every capture. For comparison, a random split inflated macro-F1 by about 6 points.

**Metrics:** accuracy, precision, recall, F1-score (macro), false positive rate (FPR), training time and inference time.

---

## Results (Objective 1)

| Model | Macro-F1 | Accuracy | Precision | Recall | FPR | Inference (µs/pkt) |
|---|---|---|---|---|---|---|
| **Random Forest** | **0.884** | **0.943** | **0.925** | 0.857 | **1.6%** | 362 |
| XGBoost | 0.877 | 0.937 | 0.909 | 0.853 | 2.4% | 40 |
| Decision Tree | 0.871 | 0.929 | 0.887 | 0.857 | 3.7% | 18 |
| KNN (k = 5) | 0.828 | 0.920 | 0.858 | 0.811 | 2.9% | 194 |
| Naive Bayes | 0.800 | 0.680 | 0.833 | 0.910 | 43.2% | 26 |
| SVM (RBF) | 0.779 | 0.714 | 0.805 | 0.802 | 33.0% | 249 |
| Logistic Regression | 0.773 | 0.716 | 0.801 | 0.792 | 32.2% | 74 |
| One-Class SVM\* | 0.792 | 0.883 | 0.737 | 0.856 | 10.8% | 17 |
| Isolation Forest\* | 0.676 | 0.793 | 0.573 | 0.824 | 21.8% | 107 |
| Majority baseline | 0.170 | 0.738 | 0.148 | 0.200 | 0.0% | 29 |

\* Unsupervised; scores are for binary attack-vs-normal detection.

**Key findings**

- **Random Forest** had the best macro-F1 and the lowest false positive rate. **XGBoost** is statistically tied and about 9× faster at inference.
- **RA-Flood and Rogue-RA** are detected almost perfectly (F1 ≈ 0.99), and **NS/NA Spoofing** reaches F1 0.94.
- **DDoS** recall is 0.44, because the captured flood resembles normal ping traffic in rate and size. It will be recaptured.
- The most important features are per-source inter-arrival time, per-source rate and IPs per MAC. These are the per-node behaviour signals the trust score will use.

---

## How to Reproduce

### 1. Extract features from the captures

Requirements: Python 3, `scapy`, `pandas`

```bash
pip install scapy pandas

# one argument per capture, as  path:Label
python3 extract_features.py features_raw.csv \
  "Captured Packets/normal_attack.pcapng:Normal" \
  "Captured Packets/ra_flood_capture.pcapng:RA-Flood" \
  "Captured Packets/ra_rogue_capture.pcapng:Rogue-RA" \
  "Captured Packets/spoofing_capture.pcapng:NS-NA-Spoofing" \
  "Captured Packets/ddos_capture.pcapng:DDoS"

# packet-level labels + full and ML-ready datasets
python3 label_and_finalize.py features_raw.csv NDP_Dataset_Full.csv NDP_Dataset_ML_Ready.csv
```

### 2. Train and compare the models

1. Open the notebook from `ML Detection/` in [Google Colab](https://colab.research.google.com/) (File → Upload notebook).
2. Runtime → Run all.
3. When prompted, upload `NDP_Dataset_ML_Ready.csv`.
4. The notebook downloads `objective1_results.zip`, which contains the results tables, figures and the saved best model.

---

## Tools and Technologies

| Category | Tools |
|---|---|
| Language | Python 3 |
| Testbed | VMware Workstation, Kali Linux |
| Packet tools | Wireshark, Scapy |
| ML / data | scikit-learn, XGBoost, pandas, NumPy, Matplotlib, Google Colab |
| Enforcement (planned) | ip6tables, ebtables / nftables |

---

## Roadmap

- [x] Literature review and public dataset survey
- [x] Isolated IPv6 testbed with two Kali Linux VMs
- [x] Normal traffic and four attacks captured
- [x] Feature extraction and packet-level labelling
- [x] Model training and comparison with time-block cross-validation
- [ ] Dataset expansion: 3–5 runs per attack, high-rate DDoS, DAD DoS, legitimate router (radvd) traffic
- [ ] Trust score engine
- [ ] Allow / Rate-limit / Block policy with ip6tables / nftables enforcement
- [ ] End-to-end evaluation against no-defense and static-rule baselines
- [ ] Final report, paper draft and final defense

---

## Limitations

- One capture run per attack, so evaluation by independent runs is not yet possible
- The DDoS capture is not intense enough to differ clearly from normal ping traffic
- No legitimate Router Advertisements or DAD DoS attack in the current dataset
- Lab-generated traffic on a single link may not reflect every real network

---

## Ethics and Safety

All attack scripts in this repository were run **only inside an isolated virtual network owned by the team**. Never run them on university, corporate or public networks, or on any network you do not own or have written permission to test. The datasets contain protocol headers and behaviour statistics only, with no personal user data.

---

## Team

| Member | ID | Role |
|---|---|---|
| Mst. Umme Sabiha | 232311201 | Testbed & Data Lead |
| Md. Mehedi Hasan Chowdhury Mahi | 232311212 | ML Lead |
| Jannatul Ferdous Sumu | 232311204 | Trust & Access Control Lead |

**Supervisor:** Md. Arshad Wasif, Lecturer, Department of CSE, Varendra University

---

## References

1. X. Xiao, E. Vasilenko, C. Metz, K. Mishra, and N. Buraglio, "Neighbor discovery considerations in IPv6 deployments," IETF, RFC 9898, Nov. 2025.
2. Z. T. Puhl and J. Guo, "Securing IPv6 neighbor discovery address resolution with voucher-based addressing," *Network*, vol. 4, no. 3, 2024.
3. A. A. Alsadhan *et al.*, "Kernel-based machine learning intrusion detection systems for ICMPv6 DDoS detection," *Results in Engineering*, vol. 28, 2025.
4. H. Khan *et al.*, "ICMPv6-based attacks detection using federated autoencoders and reinforcement learning in dynamic networks," *Proc. ICDAM 2025*, Springer, 2025.
5. "Neighbor discovery protocol anomaly-based detection system using neural network algorithm," Springer, 2024.
6. W. Xia *et al.*, "P4NSA: P4-based security protection technology for IPv6 neighbor solicitation and advertisement spoofing," *Computers & Security*, vol. 153, 2025.
7. I. H. Hasbullah *et al.*, "Enhanced trust-based security mechanism to prevent temporal DoS vulnerabilities in IPv6 link-local networks," *J. Informatics and Web Engineering*, vol. 5, no. 2, 2026.
8. W. Aljoby *et al.*, "Rethinking IPv6 defense: A unified edge-centric zero-trust data-plane architecture," arXiv:2602.08891, 2026.

---

*This repository is part of an ongoing undergraduate thesis. Objective 1 was presented at the first phase defense on 27 December 2026.*
