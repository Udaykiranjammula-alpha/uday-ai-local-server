# System Architecture — UDAY AI

This document provides a comprehensive technical overview of the architecture of **UDAY AI**, a local LLM inference server hosted on an Android mobile device (Redmi 7A) and accessible across a local area network (LAN).

---

## Architectural Overview

The core objective of UDAY AI is to transform a budget mobile phone into an autonomous, offline-capable AI inference node using standard open-source tools without requiring root privileges.

### End-to-End System Diagram

```mermaid
flowchart TD
    subgraph ClientTier ["1. Client Tier (Laptop)"]
        Browser["Web Browser (Chrome / Edge / Firefox)"]
        HTTPClient["Custom HTTP / REST Client (curl / scripts)"]
    end

    subgraph NetworkTier ["2. Network Tier (Local Wi-Fi)"]
        WLAN["Wi-Fi Access Point (Local Subnet e.g. 192.168.1.0/24)"]
    end

    subgraph HostTier ["3. Host Device: Xiaomi Redmi 7A"]
        subgraph Hardware ["Hardware Specs"]
            CPU["Qualcomm Snapdragon 439 (8x Cortex-A53)"]
            RAM["2 GB LPDDR3 RAM"]
            Storage["Internal eMMC 5.1 Storage"]
        end

        subgraph AndroidSystem ["Android OS"]
            Kernel["Linux Kernel & Android Runtime"]
            PowerMgmt["Wake Lock & Low Memory Killer (LMK)"]
        end

        subgraph TermuxEnv ["Termux Runtime (Userland)"]
            Shell["Bash Shell"]
            LlamaServerBin["llama-server Binary (Native ARM64 / ARMv7l)"]
        end

        subgraph InferenceCore ["Inference Core"]
            LlamaCPP["llama.cpp C/C++ Engine (ARM NEON)"]
            ModelWeights["Qwen 2.5 0.5B Instruct (Q2_K GGUF)"]
        end
    end

    Browser -->|HTTP GET :8080 (Web UI)| WLAN
    HTTPClient -->|HTTP POST :8080 (/v1/chat/completions)| WLAN
    WLAN -->|Port 8080 Binding (0.0.0.0)| LlamaServerBin
    LlamaServerBin --> LlamaCPP
    LlamaCPP --> ModelWeights
    ModelWeights -.->|Tensor Calculations| CPU
```

---

## Detailed Component Breakdown

### 1. Client Tier
* **Laptop Web Browser**: Interacts with the embedded web interface served directly by `llama-server`.
* **REST Clients**: Can send requests formatted as OpenAI-compatible JSON payloads (`POST /v1/chat/completions`) or native llama.cpp payloads (`POST /completion`).

### 2. Network Tier
* **Transport**: TCP/IP over local 802.11 b/g/n Wi-Fi network.
* **Addressing**: Private IPv4 subnet (RFC 1918, e.g., `192.168.x.x`).
* **Port**: Non-privileged port `8080`.
* **Scope**: Communication is strictly contained within the local area network. There is no external port forwarding, dynamic DNS, or public cloud routing involved.

### 3. Host & Runtime Tier (Redmi 7A & Termux)
* **Device**: Xiaomi Redmi 7A.
* **Processor**: Qualcomm Snapdragon 439 (8 cores, ARM Cortex-A53 up to 2.0 GHz).
* **System RAM**: 2 GB total physical RAM.
* **Environment**: Termux, providing a POSIX-compliant Linux userland environment on Android without requiring root access.

### 4. Inference Engine (`llama.cpp`)
* **Engine**: [llama.cpp](https://github.com/ggerganov/llama.cpp) compiled from source on the device using `clang` and `cmake`.
* **Optimizations**: Utilizes ARM NEON SIMD vector extensions for accelerated FP16/int4/int2 matrix multiplication on ARM Cortex-A53 cores.
* **Process**: `llama-server` operates as a persistent daemon process handling HTTP requests, context management, prompt tokenization, inference evaluation, and token streaming.

### 5. Model Tier
* **Base Architecture**: Qwen 2.5 (0.5 Billion Parameters), Instruct fine-tuned.
* **Format**: GGUF (GPT-Generated Unified Format).
* **Quantization**: `Q2_K` (2-bit K-quantization), specifically chosen to fit within the constrained 2 GB memory footprint of the device.

---

## Inference Execution Flow

```mermaid
sequenceDiagram
    autonumber
    actor Laptop as Laptop / Browser
    participant Server as llama-server (:8080)
    participant Tokenizer as llama.cpp Tokenizer
    participant KV as KV Cache Context Memory
    participant Compute as Tensor Compute (ARM NEON)
    participant Model as Qwen 2.5 0.5B (Q2_K)

    Laptop->>Server: HTTP POST /v1/chat/completions (User Prompt)
    Server->>Tokenizer: Encode prompt string into token IDs
    Tokenizer->>KV: Allocate tokens in context window
    Note over KV: Checks context boundaries (e.g. 2048 limit)
    alt Context Size Exceeded
        KV-->>Server: Error: Context limit reached
        Server-->>Laptop: HTTP 400 Bad Request ("request exceeds the available context size")
    else Context Available
        loop Next Token Generation (Autoregressive)
            Server->>Compute: Execute forward pass for active token
            Compute->>Model: Read Q2_K quantized weights
            Compute-->>Server: Calculate logits and sample next token
            Server-->>Laptop: Stream token chunk via Server-Sent Events (SSE)
        end
        Server-->>Laptop: End of Stream signal [DONE]
    end
```

---

## Memory Budget & Resource Constraints (2 GB Device)

Operating an LLM server on an Android device with only 2 GB of physical RAM requires precise memory management.

```text
+-------------------------------------------------------------+
|                 Total Physical RAM: ~1850 MB                 |
+------------------------------------+------------------------+
| Android OS & System Services       | Free for Termux & LLM  |
| (~1050 MB - 1150 MB)               | (~700 MB - 800 MB)     |
+------------------------------------+------------------------+
                                     |  llama-server Process  |
                                     |  - Model Weights:      |
                                     |    ~280 MB - 340 MB    |
                                     |  - KV Cache (2048 ctx):|
                                     |    ~100 MB - 150 MB    |
                                     |  - Working Buffer:     |
                                     |    ~80 MB - 120 MB     |
                                     |  Total: ~460 - 610 MB  |
                                     +------------------------+
```

### Memory Strategies Applied:
1. **Aggressive Quantization (`Q2_K`)**:
   Reduces the 0.5B model weight footprint to ~300 MB, fitting comfortably in memory.
2. **Context Window Sizing**:
   Limiting the context window between 1024 and 2048 tokens limits KV cache memory allocation.
3. **Background Android App Hygiene**:
   Closing third-party applications prevents Android's Low Memory Killer (LMK) from reaping the Termux daemon.
