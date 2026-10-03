# Troubleshooting Guide — UDAY AI

This document covers operational issues, edge cases, and known limitations encountered when running `llama-server` on an Android device (Redmi 7A, 2 GB RAM).

---

## 1. Context Size Exceeded Error

### Symptom
During testing, an API request or web UI submission fails with an error similar to:
```text
HTTP 400 Bad Request
"error": {
    "message": "request exceeds the available context size",
    "type": "invalid_request_error"
}
```

### Technical Root Cause
This error is **a limitation of the current runtime configuration, not a software failure**. 
Large Language Models process inputs and outputs within a bounded attention buffer known as the **context window** (defined by the `-c` or `--ctx-size` flag when starting `llama-server`).

When the combined token count of the prompt, chat history, and requested generation tokens exceeds this configured window, the server safely rejects the request to prevent illegal memory addressing.

### Resolution & Trade-Offs
You can adjust the context window by modifying the `-c` parameter in `start-server.sh`:

```bash
# Example: Setting context size to 3072 or 4096 tokens
CTX_SIZE=4096 ./start-server.sh
```

> **Important Hardware Memory Note**:
> On the **Redmi 7A with 2 GB RAM**, increasing the context window requires allocating significantly more physical memory for the Key-Value (KV) cache. 
> * At `2048` tokens, KV cache memory footprint is lightweight (~100 MB).
> * At `4096` tokens, KV cache memory allocation doubles and may strain available memory, potentially triggering Android's Low Memory Killer (LMK) or slowing down token evaluation.
> * For stable operation on 2 GB RAM, a context size of **1024 to 2048 tokens** is recommended for short-to-medium interactions.

---

## 2. Process Terminated ("Killed" / Android OOM)

### Symptom
`llama-server` abruptly shuts down and the Termux console simply displays:
```text
Killed
```

### Technical Root Cause
Android's **Low Memory Killer (LMK)** monitors system-wide memory pressure. When available physical RAM drops below the threshold required by the operating system, Android forcibly terminates high-memory background processes.

### Resolutions:
1. **Close Background Android Applications**: Before launching the server, clear recent apps to free up system RAM.
2. **Verify Model Quantization**: Ensure you are using the `Q2_K` quantized GGUF build (`~300 MB`), not larger models or higher bit-rates (`Q4_K`, `Q8_0`, `FP16`) which will exceed the 2 GB memory ceiling.
3. **Decrease Context Window**: Lower `-c` to `1024`:
   ```bash
   CTX_SIZE=1024 ./start-server.sh
   ```
4. **Reduce Worker Threads**: Limit thread count to `4` (or `2` if system memory is critically low).

---

## 3. Cannot Connect to Server from Laptop Browser

### Symptom
Browser displays `ERR_CONNECTION_REFUSED` or `ERR_CONNECTION_TIMED_OUT` when loading `http://<phone-ip>:8080`.

### Checklist & Resolutions:
1. **Binding Address**:
   Verify that `llama-server` was started with `--host 0.0.0.0` (default in `start-server.sh`). If bound to `127.0.0.1`, the server will refuse all external network requests.
2. **Common Wi-Fi Network**:
   Both the laptop and the Redmi 7A must be connected to the exact same Wi-Fi subnet. Verify IP addresses:
   - On Phone: `ip -4 addr show wlan0`
   - On Laptop: `ipconfig` (Windows) or `ifconfig` / `ip addr` (Linux/macOS)
   - Ensure the first three octets match (e.g., both `192.168.1.xxx`).
3. **Access Point (AP) Isolation**:
   Some public or university Wi-Fi routers enable "AP Isolation" or "Client Isolation", which forbids wireless devices from communicating with one another. If this is active, connect the laptop to the Android phone's portable Wi-Fi hotspot instead.
4. **Firewall / Antivirus**:
   Ensure laptop firewall allows outgoing TCP traffic to port `8080`.

---

## 4. Server Freezes When Phone Display Locks

### Symptom
Inference stops or the connection drops whenever the Redmi 7A screen turns off.

### Root Cause
Android power management enters deep sleep (Doze mode) to conserve battery.

### Resolutions:
1. **Acquire Termux Wake Lock**:
   Execute the following in Termux:
   ```bash
   termux-wake-lock
   ```
   A notification will appear indicating that Termux is holding a CPU wake-lock.
2. **Disable Android Battery Optimization**:
   Navigate to **Settings &rarr; Apps &rarr; Manage Apps &rarr; Termux &rarr; Battery Saver**, and select **No Restrictions**.
3. **Keep Phone Plugged into Power**:
   Avoid running prolonged inference on low battery.

---

## 5. Thermal Throttling & Sluggish Generation

### Symptom
Token generation speed slows down significantly after several consecutive prompts.

### Root Cause
The Qualcomm Snapdragon 439 is a passively cooled mobile SoC. Sustained multi-core execution generates heat, causing the Android kernel's thermal governor to reduce CPU frequency.

### Resolutions:
* Set `-t 4` instead of `-t 8`. Utilizing 4 threads leaves the remaining cores free for background tasks and keeps heat output in check.
* Remove any thick protective phone case during extended inference sessions to improve passive dissipation.
