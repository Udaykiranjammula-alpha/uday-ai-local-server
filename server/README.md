# Server Component — UDAY AI

This directory contains configuration scripts and documentation for running the local inference server on an Android device using `llama-server` (part of [llama.cpp](https://github.com/ggerganov/llama.cpp)).

---

## Overview

In the UDAY AI architecture, the **Redmi 7A** functions as a self-contained AI server within the local Wi-Fi network. The core server binary (`llama-server`) provides:

1. **Local Model Execution**: CPU-based tensor computation using ARM NEON optimizations.
2. **HTTP API**: High-performance HTTP server exposing REST endpoints compatible with the OpenAI API specification and native llama.cpp endpoints.
3. **Embedded Web UI**: An integrated web interface served directly from the root path (`/`).

---

## Directory Structure

```text
server/
├── start-server.sh     # Executable Bash startup script for Termux
└── README.md           # Technical documentation and execution guide
```

---

## Script: `start-server.sh`

The `start-server.sh` script automates server initialization in the Termux environment on Android, detecting network interfaces and providing safe defaults tailored for low-RAM hardware.

### Default Configuration Parameters

| Parameter | Environment Variable | Default Value | Notes |
| :--- | :--- | :--- | :--- |
| **Model Path** | `MODEL_PATH` | `$HOME/models/qwen2.5-0.5b-instruct-q2_k.gguf` | Path to quantized GGUF weights |
| **Host Address** | `HOST` | `0.0.0.0` | Binds to all network interfaces for Wi-Fi access |
| **Port** | `PORT` | `8080` | Port for incoming HTTP requests |
| **Context Window** | `CTX_SIZE` | `2048` | Context window in tokens (adjustable) |
| **CPU Threads** | `THREADS` | `4` | Matched for the Snapdragon 439 octa-core CPU |

### Running the Script

1. Make the script executable:
   ```bash
   chmod +x start-server.sh
   ```

2. Run with default parameters:
   ```bash
   ./start-server.sh
   ```

3. Run with custom parameters:
   ```bash
   MODEL_PATH="$HOME/models/custom-model.gguf" CTX_SIZE=1024 THREADS=4 ./start-server.sh
   ```

---

## Parameter Breakdown

* `--host 0.0.0.0`:
  By default, servers often bind to `127.0.0.1` (localhost), which only accepts connections originating from the phone itself. Binding to `0.0.0.0` allows the server to accept connections from other devices on the same local Wi-Fi network (such as a laptop).
* `--port 8080`:
  Non-privileged port accessible without root permissions on Android.
* `-m, --model <path>`:
  Direct path to the quantized GGUF file (`Qwen 2.5 0.5B Instruct Q2_K`).
* `-c, --ctx-size <tokens>`:
  Determines the size of the attention context window. On a device with 2 GB total system RAM, setting this between `1024` and `2048` leaves sufficient head-room for Android system services. Setting context too high may trigger Android's Low Memory Killer (LMK). Setting context too low may result in the `"request exceeds the available context size"` error for long prompts.
* `-t, --threads <num>`:
  The number of worker threads assigned to tensor calculations. The Snapdragon 439 on the Redmi 7A features 8 ARM Cortex-A53 cores. Allocating 4 threads provides solid inference performance while maintaining thermal stability and preventing aggressive throttling.

---

## API Endpoints Exposed by `llama-server`

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Web UI frontend served directly by `llama-server` |
| `POST` | `/v1/chat/completions` | OpenAI-compatible chat completion endpoint |
| `POST` | `/completion` | Native llama.cpp prompt completion endpoint |
| `GET` | `/health` | Health check endpoint returning server status |

---

## Running in the Background on Android

To prevent Android from terminating the server when Termux is placed in the background or when the phone screen turns off:

1. **Acquire Termux Wake Lock**:
   ```bash
   termux-wake-lock
   ```
   This keeps the CPU active even when the display is sleeping.

2. **Disable Battery Optimization**:
   In Android Settings &rarr; Apps &rarr; Termux &rarr; Battery Saver &rarr; Set to **No restrictions**.

3. **Session Persistence**:
   Use `tmux` or `nohup` to run the server inside a persistent session:
   ```bash
   pkg install tmux
   tmux new -s llm-server
   ./start-server.sh
   # Detach with: Ctrl+B, then D
   ```
