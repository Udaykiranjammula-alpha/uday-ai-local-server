#!/usr/bin/env bash
# ==============================================================================
# UDAY AI — Local LLM Server on Android
# Script: start-server.sh
# Purpose: Start llama-server on Termux (Android) with Qwen 2.5 0.5B Instruct GGUF
# Hardware Target: Redmi 7A (2 GB RAM)
# ==============================================================================

set -euo pipefail

# --- Default Configuration ---
DEFAULT_MODEL_DIR="${HOME}/models"
DEFAULT_MODEL_NAME="qwen2.5-0.5b-instruct-q2_k.gguf"
MODEL_PATH="${MODEL_PATH:-${DEFAULT_MODEL_DIR}/${DEFAULT_MODEL_NAME}}"

HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8080}"

# Context window configuration:
# On devices with 2 GB RAM (such as Redmi 7A), a context window between 1024 and
# 2048 tokens balances memory consumption and prompt capacity.
# If you encounter "request exceeds the available context size", increase this
# value (e.g. to 4096) if sufficient free RAM exists.
CTX_SIZE="${CTX_SIZE:-2048}"

# Thread configuration:
# Redmi 7A is equipped with Qualcomm Snapdragon 439 (8x Cortex-A53).
# 4 threads offer balanced performance without excessive thermal throttling.
THREADS="${THREADS:-4}"

# --- Binary Discovery ---
find_llama_server() {
    if command -v llama-server >/dev/null 2>&1; then
        command -v llama-server
    elif [ -x "./llama-server" ]; then
        echo "./llama-server"
    elif [ -x "${HOME}/llama.cpp/build/bin/llama-server" ]; then
        echo "${HOME}/llama.cpp/build/bin/llama-server"
    elif [ -x "${HOME}/llama.cpp/llama-server" ]; then
        echo "${HOME}/llama.cpp/llama-server"
    else
        echo ""
    fi
}

LLAMA_SERVER_BIN="$(find_llama_server)"

echo "=========================================================="
echo "           UDAY AI - Local LLM Server on Android          "
echo "=========================================================="
echo "Device: Redmi 7A (2 GB RAM)"
echo "Model:  Qwen 2.5 0.5B Instruct (Q2_K GGUF)"
echo "----------------------------------------------------------"

# --- Verification Checks ---
if [ -z "${LLAMA_SERVER_BIN}" ]; then
    echo "[!] Error: 'llama-server' executable could not be found."
    echo "    Please verify that llama.cpp was compiled successfully."
    echo "    Refer to docs/setup.md for compilation instructions."
    exit 1
fi

if [ ! -f "${MODEL_PATH}" ]; then
    echo "[!] Error: Model file not found at: ${MODEL_PATH}"
    echo "    Expected: ${DEFAULT_MODEL_NAME}"
    echo "    Download the GGUF model and place it in ${DEFAULT_MODEL_DIR}/"
    echo "    or pass a custom path: MODEL_PATH=/path/to/model.gguf ./start-server.sh"
    exit 1
fi

# --- IP Address Detection (wlan0) ---
DEVICE_IP="127.0.0.1"
if command -v ip >/dev/null 2>&1; then
    WLAN_IP="$(ip -4 addr show wlan0 2>/dev/null | grep -oP '(?<=inet\s)\d+(\.\d+){3}' | head -n 1 || true)"
    if [ -n "${WLAN_IP}" ]; then
        DEVICE_IP="${WLAN_IP}"
    fi
elif command -v ifconfig >/dev/null 2>&1; then
    WLAN_IP="$(ifconfig wlan0 2>/dev/null | grep -oP '(?<=inet\s)\d+(\.\d+){3}' | head -n 1 || true)"
    if [ -n "${WLAN_IP}" ]; then
        DEVICE_IP="${WLAN_IP}"
    fi
fi

echo "[*] Server Binary: ${LLAMA_SERVER_BIN}"
echo "[*] Model Path:    ${MODEL_PATH}"
echo "[*] Host:          ${HOST}"
echo "[*] Port:          ${PORT}"
echo "[*] Context Size:  ${CTX_SIZE} tokens"
echo "[*] CPU Threads:   ${THREADS}"
echo "----------------------------------------------------------"
echo "[+] Local Device URL:   http://127.0.0.1:${PORT}"
echo "[+] Network Access URL: http://${DEVICE_IP}:${PORT}"
echo "    (Access this URL from your laptop browser on the same Wi-Fi)"
echo "=========================================================="
echo "Starting llama-server..."

exec "${LLAMA_SERVER_BIN}" \
    -m "${MODEL_PATH}" \
    --host "${HOST}" \
    --port "${PORT}" \
    -c "${CTX_SIZE}" \
    -t "${THREADS}"
