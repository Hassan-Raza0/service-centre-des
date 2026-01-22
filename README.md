# Multi-Channel Service Centre DES (Simulation Techniques)

This repository contains two independent Discrete Event Simulation (DES) implementations for a multi-channel customer service centre (phone, email, live chat) using Python + SimPy.

It supports the three required scenarios:
- Baseline
- Peak demand
- Improvement scenario

Each student variant has different assumptions, parameters, and model behavior (Student A includes abandonment; Student B uses priority-based scheduling).

## Setup
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
