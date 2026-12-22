# UDAY AI — Local LLM Server on Android

## [Interactive preview](https://udaykiranjammula-alpha.github.io/uday-ai-local-server/)

Use `python server/live_view.py four.jsonl` on a Tk desktop to watch first-token delay in an accessible growing UTF-8 log. Import the finished file on the site to review records. Six host tests passed. Performance on the Redmi remains unverified.


![Android](https://img.shields.io/badge/Platform-Android-3DDC84?style=flat&logo=android&logoColor=white)
![Termux](https://img.shields.io/badge/Environment-Termux-black?style=flat&logo=gnubash&logoColor=white)
![llama.cpp](https://img.shields.io/badge/Inference-llama.cpp-blue?style=flat)
![Model](https://img.shields.io/badge/Model-Qwen%202.5%200.5B%20Instruct-orange?style=flat)
![Quantization](https://img.shields.io/badge/Quant-Q2__K%20GGUF-purple?style=flat)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)
![Network](https://img.shields.io/badge/Network-Local%20Wi--Fi%20(LAN)-teal?style=flat)

---

## 1. Project Overview

**UDAY AI** is a working implementation of a local, on-device Large Language Model (LLM) inference server running entirely on an entry-level Android smartphone (**Xiaomi Redmi 7A** with **2 GB RAM**).

By utilizing **Termux** as a native Linux userland and compiling **llama.cpp** directly on the device, the smartphone runs a pretrained, quantized **Qwen 2.5 0.5B Instruct GGUF** model and exposes an HTTP API on port `8080`. Other devices on the same local Wi-Fi network—such as a laptop—can connect directly to the phone via a web browser to perform interactive text generation with zero cloud dependency.

> **Important Technical Clarification**:
> * This project utilizes a **pretrained, quantized model** released by the Qwen team. I did **not** train the model, nor did I build an LLM from scratch.
> * The system operates strictly as a **local inference server** over a private Wi-Fi network. It is **not** a cloud-scale deployment, not publicly exposed to the internet, and not intended as a production-grade enterprise system.

---

## 2. Project Motivation

1. **Edge AI on Constrained Hardware**: Demonstrating that modern quantized open-weights models can run locally on budget, legacy hardware with severe RAM constraints (2 GB).
2. **Complete Data Privacy**: Running inference fully on-device ensures no prompt or data leaves the local Wi-Fi network.
3. **Hardware Repurposing**: Transforming retired or spare smartphones into dedicated local AI micro-servers.
4. **Quantization Exploration**: Evaluating the real-world operational trade-offs of low-bit quantization (`Q2_K`) and context window memory limits on ARM Cortex-A53 architectures.

---

## 3. Features

* **100% On-Device Inference**: Every token is evaluated on the smartphone's CPU using ARM NEON vector instructions.
* **Native Compilation**: Built directly in Termux using Clang and CMake without cross-compilation toolchains.
* **Low Memory Footprint**: Configured with a `Q2_K` quantized GGUF model to stay within the phone's 2 GB RAM limit.
* **Local Network Accessibility**: Listens on `0.0.0.0:8080`, allowing laptops, tablets, and desktops on the same Wi-Fi subnet to access the server.
* **Built-in Web Interface**: Includes `llama-server`'s integrated web UI, requiring zero client setup on connecting devices.
* **OpenAI-Compatible REST API**: Exposes `/v1/chat/completions` and `/completion` endpoints for programmatic access via `curl`, Python, or other HTTP clients.
* **No Root Required**: Operates entirely within standard Android user permissions via Termux.

---

## 4. Hardware

The project was executed and verified on the following physical device:

| Component | Specification |
| :--- | :--- |
| **Device Model** | Xiaomi Redmi 7A |
| **System-on-Chip (SoC)** | Qualcomm Snapdragon 439 (12 nm) |
| **CPU Architecture** | Octa-core ARM Cortex-A53 (4x 1.95 GHz + 4x 1.45 GHz) |
| **Total Physical RAM** | **2 GB** LPDDR3 |
| **Internal Storage** | 16 GB / 32 GB eMMC 5.1 |
| **Operating System** | Android (with Linux Kernel) |
| **Networking** | 802.11 b/g/n Wi-Fi (2.4 GHz) |

---

## 5. Software Stack

| Layer | Technology | Role / Purpose |
| :--- | :--- | :--- |
| **Host Userland** | [Termux](https://termux.dev/) | POSIX terminal and Linux environment on Android |
| **Compiler Toolchain** | Clang (LLVM) & CMake | Native C/C++ compilation on ARM architecture |
| **Inference Engine** | [llama.cpp](https://github.com/ggerganov/llama.cpp) | High-performance CPU-based tensor evaluation |
| **Server Binary** | `llama-server` | Built-in HTTP server handling REST requests and web UI |
| **Base Model** | Qwen 2.5 0.5B Instruct | Pretrained autoregressive transformer by Alibaba Cloud |
| **Model Format** | GGUF | Quantized binary format optimized for llama.cpp |
| **Quantization Scheme** | `Q2_K` (2-bit K-quant) | Extreme compression to fit model + KV cache in 2 GB RAM |
| **Client Interface** | Web Browser (Laptop) | Accesses UI and sends requests over local Wi-Fi |

---

## 6. Architecture

### System Flowchart

```mermaid
flowchart LR
    A[Laptop / Browser] -->|Wi-Fi| B[Redmi 7A]
    B --> C[Termux]
    C --> D[llama.cpp]
    D --> E[Qwen 2.5 0.5B GGUF]
    D --> F[llama-server :8080]
    F --> A
```

### Detailed Network & Layer Architecture

```mermaid
flowchart TD
    subgraph Client ["Client Layer (Laptop)"]
        LaptopBrowser["Web Browser (Chrome / Edge / Firefox)"]
    end

    subgraph Network ["Local Network Layer"]
        LocalWLAN["Local Wi-Fi Network (e.g. 192.168.1.0/24)"]
    end

    subgraph MobileDevice ["Server Layer (Redmi 7A — 2 GB RAM)"]
        subgraph OS ["Android OS"]
            AndroidKernel["Linux Kernel & Android System"]
            TermuxEnv["Termux Userland Environment"]
        end

        subgraph Runtime ["Execution Engine"]
            ServerProcess["llama-server (Listening on 0.0.0.0:8080)"]
            Engine["llama.cpp Core Engine (ARM NEON)"]
            ModelWeights["Pretrained Qwen 2.5 0.5B (Q2_K GGUF)"]
        end
    end

    LaptopBrowser <-->|HTTP Requests / Responses| LocalWLAN
    LocalWLAN <-->|Port 8080| ServerProcess
    ServerProcess --> Engine
    Engine --> ModelWeights
```

---

## 7. How It Works

1. **Daemon Initialization**:
   `llama-server` is started in Termux on the Redmi 7A, loading `qwen2.5-0.5b-instruct-q2_k.gguf` into memory. It binds to all available network interfaces (`0.0.0.0`) on port `8080`.
2. **Client Request**:
   A laptop on the same local Wi-Fi opens `http://<phone-ip>:8080` in a web browser. The laptop downloads the lightweight web UI assets directly from the phone.
3. **Prompt Submission**:
   The user types a prompt into the web UI. The browser issues an HTTP `POST` request to the phone's API.
4. **On-Device Evaluation**:
   `llama.cpp` tokenizes the input text, populates the KV cache within the allocated context window, and executes the forward pass across the Snapdragon 439 CPU cores using ARM NEON instructions.
5. **Streaming Response**:
   Generated tokens are streamed back in real-time over the local Wi-Fi using Server-Sent Events (SSE), rendering the response in the laptop browser.

---

## 8. Installation

Follow these steps within the Termux application on the Android device:

```bash
# 1. Update and upgrade package repositories
pkg update && pkg upgrade -y

# 2. Acquire wake lock to keep CPU active when display is off
termux-wake-lock

# 3. Install core build tools and utilities
pkg install -y git cmake clang make curl jq
```

---

## 9. llama.cpp Build Process

Compile `llama.cpp` natively on the Redmi 7A:

```bash
# 1. Clone the repository
git clone https://github.com/ggerganov/llama.cpp.git
cd llama.cpp

# 2. Configure build with CMake (OpenMP disabled for Termux stability)
cmake -B build -DGGML_OPENMP=OFF

# 3. Build the llama-server executable (using 4 threads for build stability)
cmake --build build --config Release -j 4 --target llama-server

# 4. Verify binary creation
ls -l build/bin/llama-server
```

---

## 10. Model Setup

Download the pretrained **Qwen 2.5 0.5B Instruct** model quantized with **Q2_K** into a dedicated models directory:

```bash
# Create directory
mkdir -p ~/models
cd ~/models

# Download pretrained GGUF file from Hugging Face
curl -L -o qwen2.5-0.5b-instruct-q2_k.gguf \
  "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q2_k.gguf"

# Verify model file (approx. 300 MB)
ls -lh qwen2.5-0.5b-instruct-q2_k.gguf
```

---

## 11. Starting the Server

You can start the server directly or using the provided helper script:

### Using the Helper Script
```bash
cd ~/uday-ai-local-server/server
chmod +x start-server.sh
./start-server.sh
```

### Direct Command
```bash
~/llama.cpp/build/bin/llama-server \
  -m ~/models/qwen2.5-0.5b-instruct-q2_k.gguf \
  --host 0.0.0.0 \
  --port 8080 \
  -c 2048 \
  -t 4
```

### Parameter Reference:
* `--host 0.0.0.0`: Binds the server to all network interfaces so local network devices can connect.
* `--port 8080`: Port number for HTTP traffic.
* `-c 2048`: Configures context window size to 2048 tokens.
* `-t 4`: Allocates 4 CPU threads to balance speed and thermal output.

---

## 12. Connecting From Another Device

1. Identify the Redmi 7A's Wi-Fi IP address in Termux:
   ```bash
   ip -4 addr show wlan0 | grep -oP '(?<=inet\s)\d+(\.\d+){3}'
   ```
   *(Example output: `192.168.1.45`)*
2. Connect your laptop to the **same Wi-Fi network**.
3. Open a browser on your laptop and navigate to:
   ```text
   http://192.168.1.45:8080
   ```
4. The llama.cpp web chat interface will load. Type your prompt and press **Submit**.

---

## 13. Example API Usage

In addition to the web browser interface, `llama-server` provides programmatic REST endpoints.

### OpenAI-Compatible Chat Completion (`curl`)

```bash
curl http://192.168.1.45:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "system", "content": "You are a concise, helpful assistant."},
      {"role": "user", "content": "Explain what a local LLM is in two sentences."}
    ],
    "temperature": 0.7,
    "max_tokens": 100
  }'
```

### Native llama.cpp Completion (`curl`)

```bash
curl http://192.168.1.45:8080/completion \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "The primary advantage of running models locally is",
    "n_predict": 60
  }'
```

### Python Client Example

```python
import requests

SERVER_URL = "http://192.168.1.45:8080/v1/chat/completions"

payload = {
    "messages": [
        {"role": "user", "content": "What are the benefits of edge computing?"}
    ],
    "max_tokens": 120,
    "temperature": 0.6
}

response = requests.post(SERVER_URL, json=payload)
data = response.json()
print(data["choices"][0]["message"]["content"])
```

---

## 14. Screenshots

The following reference screenshots document the deployment, server execution, and live inference verification:

| Evidence | Reference Image |
| :--- | :--- |
| **Termux Environment & Compilation**<br>Installing tools, cloning llama.cpp, and building natively. | ![Termux Setup](screenshots/termux-setup.jpg) |
| **Server Startup & Network Binding**<br>`llama-server` initializing on `0.0.0.0:8080` with Qwen 2.5 0.5B. | ![llama-server](screenshots/llama-server.jpg) |
| **Web Interface on Laptop**<br>Laptop browser connected to the phone over Wi-Fi. | ![Web Interface](screenshots/local-web-interface.jpg) |
| **On-Device Inference Verification**<br>Submitting prompts and receiving streaming responses. | ![Inference Test](screenshots/inference-test.jpg) |

*(See [docs/screenshots.md](docs/screenshots.md) for full descriptions).*

---

## 15. Performance Observations

* **Memory Usage**: The `Q2_K` model weights occupy approximately ~300 MB of RAM. With a context window of 2048 tokens and internal buffers, total process memory stays within **450 MB – 600 MB**, leaving enough headroom for Android system services on a 2 GB device.
* **Thermal Management**: The Qualcomm Snapdragon 439 is passively cooled. Allocating **4 threads** (`-t 4`) provides stable sustained token throughput without rapid thermal throttling. Utilizing all 8 cores leads to noticeable thermal throttling over prolonged sessions.
* **Cold Start Time**: The server initializes and maps model weights into memory in under 5 seconds.
* **Interaction Latency**: Time-to-first-token is rapid for short prompts, making interactive queries practical for basic tasks.

---

## 16. Current Limitations

### Context Window Boundary
During testing, an API request produced the following error:
```text
"request exceeds the available context size"
```
* **Explanation**: This occurs when an input prompt (plus generation allowance) exceeds the configured context window limit (`-c 2048`).
* **Design Trade-off**: This is **a limitation of the current configuration, not a software failure**. While the context size parameter can be increased (e.g. to 4096), allocating a larger KV cache requires additional RAM. On a 2 GB physical RAM device, a larger context window increases memory pressure and risks triggering Android's Low Memory Killer (LMK).
* **Mitigation**: Keep inputs concise or configure the context window according to the specific prompt size required.

### Hardware & Model Constraints
* **Compute Capacity**: As a 0.5-billion parameter model quantized to 2 bits (`Q2_K`), reasoning capacity and factual breadth are limited compared to larger parameter models.
* **Local Network Boundary**: The server is only reachable within the local Wi-Fi subnet; it is not accessible remotely.
* **Power Drain**: Sustained CPU inference increases battery consumption; keeping the phone connected to a charger during extended testing is recommended.

---

## 17. Security Considerations

* **Private Network Scope**: The server transmits unencrypted plain HTTP traffic over port `8080`. It is intended solely for private, trusted home/lab Wi-Fi networks.
* **No Authentication Layer**: `llama-server` does not implement API key verification or user access controls out-of-the-box.
* **No Public Exposure**: Do not forward port `8080` to the public internet or expose the device without a secure reverse proxy (e.g., Nginx with TLS and authentication) or a private VPN tunnel.

---

## 18. Future Roadmap

- [ ] **Custom Client Frontend**: Develop a lightweight, mobile-responsive standalone web interface with persistent chat history.
- [ ] **Token Meter & Context Guard**: Add frontend visual warnings when input approaches context limits to avoid context errors.
- [ ] **Secure Remote Tunneling**: Explore private mesh VPN access (such as WireGuard or Tailscale) for remote connectivity without exposing open ports.
- [ ] **Dynamic Threading & Power Profiles**: Benchmark 2-thread vs 4-thread power consumption and thermal curves under varying workloads.

---

## 19. Project Status

* **Status**: **Working Proof-of-Concept / Functional Prototype**
* **Deployment Level**: Local Area Network (LAN) only
* **Production Readiness**: Not intended for production use; designed as an educational and experimental edge AI implementation.

---

## 20. Technologies Used

* [Termux](https://github.com/termux/termux-app) — Android terminal environment
* [llama.cpp](https://github.com/ggerganov/llama.cpp) — LLM inference engine in C/C++
* [Qwen 2.5](https://github.com/QwenLM/Qwen2.5) — Language model weights by Alibaba Cloud
* [Hugging Face](https://huggingface.co/) — Model weight hosting and distribution
* [CMake](https://cmake.org/) — Cross-platform build automation
* [Clang](https://clang.llvm.org/) — C/C++ compiler toolchain

---

## 21. Credits & Acknowledgments

* **llama.cpp**: Created by [Georgi Gerganov](https://github.com/ggerganov) and the open-source community for making CPU-based LLM inference accessible.
* **Qwen Team (Alibaba Cloud)**: For developing and releasing the pretrained Qwen 2.5 0.5B Instruct model weights under open licenses.
* **Termux Community**: For developing and maintaining the Linux environment platform for Android.
* **Uday**: Project architecture, native compilation, hardware deployment, and local network integration on the Redmi 7A.

## Local performance experiments

In Termux with Python 3 installed, run `HOST=127.0.0.1 THREADS=4 bash server/start-server.sh`. In a second shell run `python server/benchmark.py 4 > four.jsonl`. Stop the server and repeat with 8 in both commands. The argument labels the run. Keep model, context and starting temperature fixed. Trial zero is warm-up. Missing token rates mean the server supplied no timing data.

For an isolated interactive client run `python server/adaptive.py`. It owns port 18081 and defaults to four threads. To opt into experimental switching, supply a JSON file path with min_available_mb and optionally sensor (a readable temperature path) and max_millidegrees. Only enable this after testing both configurations on your device. Three readings and a cooldown guard switches. Requests wait in memory during reload. Closing the client discards pending work. The existing browser UI is separate.

Run `python -m unittest discover -s server` for queue and report tests. Device performance remains unverified.

### Optional Android resource telemetry

Pass `--pid PID` to the benchmark for process CPU usage and lifetime peak resident memory. One full CPU core equals 100%. Pass `--sensor PATH` for start and end temperatures from a readable millidegree sensor. Unavailable measurements are null. Local paths and process identifiers are omitted from reports.
