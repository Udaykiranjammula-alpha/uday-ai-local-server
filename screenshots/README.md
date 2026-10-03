# Screenshots & Reference Evidence — UDAY AI

This directory stores visual evidence and reference material demonstrating the successful deployment and local execution of the UDAY AI inference server on the Redmi 7A.

---

## Screenshot Inventory

| File Name | Description | Key Visible Information |
| :--- | :--- | :--- |
| **`termux-setup.jpg`** | Termux terminal setup & compilation | Package installation (`clang`, `cmake`), repo clone, and native build of `llama.cpp` on Android. |
| **`llama-server.jpg`** | Server initialization | Terminal logs showing `llama-server` starting on `0.0.0.0:8080`, loading `qwen2.5-0.5b-instruct-q2_k.gguf`, and reporting memory allocation. |
| **`local-web-interface.jpg`** | Web UI on laptop browser | Web browser connected to `http://<phone-ip>:8080` displaying the chat interface. |
| **`inference-test.jpg`** | Local inference test | Completed prompt and response exchange verifying on-device processing. |

---

## How to Update or Replace Reference Images

If you have fresh captures from your device:
1. Capture screenshots on your Android phone (for Termux sessions) and laptop (for web browser sessions).
2. Save or convert images to JPEG format.
3. Replace the corresponding files in this directory:
   - `termux-setup.jpg`
   - `llama-server.jpg`
   - `local-web-interface.jpg`
   - `inference-test.jpg`
4. Commit and push the updated files to your GitHub repository.
