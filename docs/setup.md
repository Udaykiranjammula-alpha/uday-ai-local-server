# Setup and Deployment Guide — UDAY AI

This guide documents the exact setup and deployment procedure used to compile `llama.cpp` and serve the quantized Qwen 2.5 0.5B model on an Android Redmi 7A.

---

## Prerequisites

### Hardware
* **Server Device**: Xiaomi Redmi 7A (2 GB RAM, Snapdragon 439).
* **Client Device**: Laptop or desktop computer equipped with a modern web browser.
* **Storage**: At least 3 GB of free internal storage on the Android device for the build toolchain and model weights.
* **Local Network**: A shared Wi-Fi network (or phone Wi-Fi hotspot) connecting both the Redmi 7A and the laptop.

### Software
* **Termux**: Terminal emulator for Android (install via [F-Droid](https://f-droid.org/packages/com.termux/) or Termux GitHub releases; do not use the deprecated Google Play version).

---

## Step 1: Initialize Termux Environment

Open Termux on the Redmi 7A and ensure all default package repositories are updated:

```bash
pkg update && pkg upgrade -y
```

Grant Termux wake-lock permissions so the CPU remains active when the display locks:

```bash
termux-wake-lock
```

---

## Step 2: Install Development Tools and Dependencies

Install the C/C++ compiler toolchain (`clang`), build automation tools (`cmake`, `make`), version control (`git`), and network utilities:

```bash
pkg install -y git cmake clang make curl
```

Verify that the compilers are installed:

```bash
clang --version
cmake --version
```

---

## Step 3: Clone and Compile llama.cpp

1. Clone the `llama.cpp` repository into Termux:
   ```bash
   git clone https://github.com/ggerganov/llama.cpp.git
   cd llama.cpp
   ```

2. Configure the build using CMake. On a 2 GB RAM device, building with 2 to 4 threads avoids compiler out-of-memory errors:
   ```bash
   cmake -B build -DGGML_OPENMP=OFF
   ```
   *(Note: `-DGGML_OPENMP=OFF` is recommended on Termux builds where OpenMP threading may encounter library compatibility quirks).*

3. Compile the `llama-server` target:
   ```bash
   cmake --build build --config Release -j 4 --target llama-server
   ```

4. Verify that the server binary was built successfully:
   ```bash
   ls -la build/bin/llama-server
   ```

---

## Step 4: Download Pretrained Quantized Model

Create a designated folder for model weights:

```bash
mkdir -p ~/models
cd ~/models
```

Download the pretrained **Qwen 2.5 0.5B Instruct** model in **Q2_K GGUF** format from Hugging Face:

```bash
curl -L -o qwen2.5-0.5b-instruct-q2_k.gguf \
  "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q2_k.gguf"
```

Verify the downloaded file size (approximately 300 MB):

```bash
ls -lh qwen2.5-0.5b-instruct-q2_k.gguf
```

---

## Step 5: Determine Redmi 7A Wi-Fi IP Address

To allow client devices on your local network to connect to the server, obtain the phone's local IP address:

```bash
ifconfig wlan0
```
*Or using the `ip` utility:*
```bash
ip -4 addr show wlan0
```

Look for the `inet` address line (for example, `192.168.1.45`).

---

## Step 6: Start `llama-server`

Run the server using either the included `start-server.sh` script or directly via the command line:

### Option A: Using `start-server.sh`
```bash
cd ~/uday-ai-local-server/server
chmod +x start-server.sh
./start-server.sh
```

### Option B: Direct Command Line
```bash
~/llama.cpp/build/bin/llama-server \
  -m ~/models/qwen2.5-0.5b-instruct-q2_k.gguf \
  --host 0.0.0.0 \
  --port 8080 \
  -c 2048 \
  -t 4
```

### Parameter Highlights:
* `--host 0.0.0.0`: Essential for accepting incoming connections across the local Wi-Fi.
* `--port 8080`: Listening port.
* `-c 2048`: Context window allocation (2048 tokens).
* `-t 4`: 4 execution threads on the Snapdragon 439 CPU.

---

## Step 7: Connect from the Laptop

1. Ensure your laptop is connected to the **same Wi-Fi network** as the Redmi 7A.
2. Open your web browser on the laptop.
3. In the address bar, enter the phone's IP and port:
   ```text
   http://192.168.1.45:8080
   ```
   *(Replace `192.168.1.45` with your phone's actual Wi-Fi IP).*
4. The llama.cpp interactive web interface will load.
5. Type a prompt and verify that inference is streamed directly from your Redmi 7A.
