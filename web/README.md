# Web Interface — UDAY AI

This directory documents the client-side user interface layer for the UDAY AI project.

---

## Current Architecture & Implementation

In the current working implementation, the web interface is provided by the built-in web frontend bundled directly into **`llama-server`** (part of `llama.cpp`).

### How It Operates

1. **Integrated Server Delivery**:
   When `llama-server` starts on the Redmi 7A (`--port 8080`), it serves static web assets directly from its embedded HTTP server at `http://<phone-ip>:8080/`.
2. **Zero Client Setup**:
   No separate Node.js, Python web server, or build step is required on either the Android device or the laptop.
3. **Local Network Connectivity**:
   The laptop connects to the server using any standard modern web browser (Chrome, Firefox, Safari, Edge) over the shared local Wi-Fi network:
   ```text
   http://<REDMI_7A_IP_ADDRESS>:8080
   ```
4. **Interactive Capabilities**:
   - Streaming text generation via Server-Sent Events (SSE).
   - Real-time prompt input and model response generation.
   - Temperature, top-k, and sampling configuration.

---

## Future Implementation Roadmap (Planned)

While the default `llama-server` UI provides a functional interface for testing and interacting with the model, future iterations will include a dedicated, lightweight custom web client:

### Planned Enhancements:
- [ ] **Custom Lightweight Frontend**: A standalone HTML5/Tailwind/Vanilla JS or React interface optimized for both mobile and desktop screens.
- [ ] **Chat Session History**: Local browser storage (`localStorage` / IndexedDB) for persisting multi-turn conversations.
- [ ] **Context Window Indicator**: Visual meter showing token utilization against the configured context window to help avoid context limit boundaries.
- [ ] **Prompt Template Presets**: Quick-select buttons for system prompts, summarization, coding assistance, and creative writing.
- [ ] **Performance Telemetry**: Live metrics display showing prompt evaluation speed and generation speed (tokens per second).

> **Note on Source Files**: In adherence to technical accuracy guidelines, custom frontend source files are not fabricated here. They are documented above as planned milestones for future versions.
