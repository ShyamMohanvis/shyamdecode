# GLM 5.2 — Developer Setup & Integration Guide
### 300M Daily Tokens, Z.ai CLI & Frontier Coding Setup
**Author:** Shyam Decode (`@shyam.decode`)  
**Resource Version:** v1.0 (November 2026)  
**Applicable Model:** GLM-5.2 (744B Mixture-of-Experts)  
**License:** MIT License (Open Weights & Source)  

---

## 1. Model Overview

GLM-5.2 is Zhipu AI / Z.ai's flagship open-weight software engineering model:
* **Total Parameters:** ~744 Billion (MoE)
* **Active Parameters:** ~40 Billion per token
* **Context Length:** 1,000,000 tokens (1M native) with *IndexShare* 2.9× FLOP reduction
* **Benchmark Parity:** Trailed Claude Opus 4.8 by only **0.7 points on FrontierSWE** (74.4 vs 75.1)

---

## 2. Step 1 — Getting Free API Tokens via Z.ai CLI

1. **Access Portal:** Navigate to `https://z.ai` or install the CLI tool:
   ```bash
   npm install -g @zai/cli
   # or via python pip
   pip install zai-cli
   ```
2. **Authorize Account:**
   ```bash
   zai login
   ```
   * Complete the browser OAuth login (GitHub or email). No credit card required for initial developer tier.
3. **Verify Token Allowance:**
   ```bash
   zai quota
   # Displays promotional active daily quota (up to 300M tokens/day during active drops)
   ```
4. **Export API Key:**
   ```bash
   export ZAI_API_KEY="your-api-key-here"
   ```

---

## 3. Step 2 — Connecting to VS Code, Cursor & Cline

GLM-5.2 provides an OpenAI-compatible endpoint:
* **Base URL:** `https://api.z.ai/v1`
* **Model Identifier:** `glm-5.2` (or `glm-5.2-coder` / `glm-5.2-flash`)

### VS Code (Continue / Roo Code / Cline Extension):
Add to your `config.json`:
```json
{
  "models": [
    {
      "title": "GLM 5.2 (Z.ai)",
      "provider": "openai",
      "model": "glm-5.2",
      "apiKey": "your-zai-api-key",
      "apiBase": "https://api.z.ai/v1"
    }
  ]
}
```

---

## 4. Step 3 — Self-Hosting the Open Weights (Local / Cloud Cluster)

For complete data sovereignty, download the official MIT-licensed weights from Hugging Face:
```bash
# Clone the repository weights
git lfs install
git clone https://huggingface.co/zai-org/GLM-5.2
```

### Hardware Requirements:
* **FP16 Unquantized:** Multi-node cluster with 16× 80GB GPUs (1.2TB+ VRAM).
* **FP8 Quantized (Recommended):** Single node with 8× NVIDIA H100 / H200 (640GB VRAM).
* **Serving Framework:** Supported on vLLM and SGLang.

```bash
# Serve with vLLM
python3 -m vllm.entrypoints.openai.api_server \
  --model zai-org/GLM-5.2 \
  --tensor-parallel-size 8 \
  --max-model-len 131072 \
  --quantization fp8
```

---

## 5. Official Resources & Verified Links

* **Official Z.ai Portal:** [https://z.ai](https://z.ai)
* **Hugging Face Checkpoint:** [https://huggingface.co/zai-org/GLM-5.2](https://huggingface.co/zai-org/GLM-5.2)
* **Technical Report & Benchmark:** FrontierSWE Software Engineering Evaluations (2026)

---
*For more code-level AI engineering breakdowns, follow **@shyam.decode** on Instagram, YouTube, and Facebook.*
