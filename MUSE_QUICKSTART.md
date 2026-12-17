# MUSE_QUICKSTART.md — Shortest Verified Path from Checkout to Final Reel

This guide gives **Muse AI** the shortest verified workflow to operate `shyamdecode` inside a Linux cloud environment (4 shared vCPUs, 6 GiB RAM limit, no GPU, no mandatory sudo).

---

## 1. Clone & Verify Environment

```bash
git clone git@github.com:ShyamMohanvis/shyamdecode.git
cd shyamdecode
chmod +x setup.sh sd
INSTALL_CHROMIUM=1 ./setup.sh
source .venv/bin/activate
```

Run the environment health check anytime:
```bash
./sd preflight
```

---

## 2. Discover Skills & Motion Techniques (Before Coding)

```bash
# Route your task to the top 3-6 relevant skills (never load all 103)
./sd route motion_design
./sd route competitor_intelligence

# Search 1,470 indexed motion techniques (filter by verified/implemented)
./sd intel "kinetic typography" --status verified --limit 3
```

---

## 3. Competitor Intelligence & Script Brief

```bash
# Track a competitor and log an outlier reel
./sd research add-competitor --handle @example_creator --median-views 15000
./sd research log-reel --handle @example_creator --url "https://instagram.com/reel/xyz" \
  --topic "AI Coding" --hook "Stop writing boilerplate" --views 90000 \
  --verified --source-url "https://github.com/example/repo"
./sd research opportunities --verified-only

# Generate a starter 6-phase storyboard JSON (48s Hybrid Navy Kallaway)
./sd storyboard --episode ep_new --topic "YOUR TOPIC" --duration 48.0 --out renders/ep_new/spec.json
```

---

## 4. Render & Verify

```bash
# Option A: Fast 5s CPU-only Python Pillow sample
./sd render --engine viral

# Option B: Full 48s 1080x1920@30fps H.264+AAC benchmark / reel (Chromium CDP + GSAP/SVG)
python scripts/run_production_benchmark.py --out-dir renders/ep_new

# Run automated QA + motion lint
./sd qa --video renders/ep_new/shyam_decode_48s_master.mp4 \
  --episode ep_new --captions renders/ep_new/bench_captions.srt \
  --out renders/ep_new/qa_report.json
```

> **Human Gate:** Automated QA passing (`PASS`) never replaces explicit owner approval before publishing.
