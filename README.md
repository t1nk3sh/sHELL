# sHELL 🐚

A Python reverse shell with a CustomTkinter GUI — built as a first networking project.

> ⚠️ **Ethical Use Only** — Run sHELL only on systems you own or have explicit permission to test. Unauthorized use is illegal.

---

## Project Structure

```
sHELL/
├── server.py        # Listener — run on YOUR machine (has the GUI)
├── client.py        # Agent   — run on the target machine
├── requirements.txt # Dependencies
└── README.md
```

---

## Dependencies

**Requires Python 3.8+**

| Package | Purpose |
|---|---|
| `customtkinter` | GUI for the server |

Everything else (`socket`, `subprocess`, `threading`) is built into Python.

```bash
pip install -r requirements.txt
```

---

## Quick Start

```bash
# 1. Install
pip install -r requirements.txt

# 2. Start the server (your machine)
python server.py

# 3. Click ▶ Start Listener in the GUI, then run the client
python client.py
```

The GUI shows `✅ Connected`. Type any shell command and press **Enter**.

---

## Usage Environments

### Localhost (default)
No changes needed. Both files connect via `127.0.0.1:9999` by default.

### LAN (two machines)
Find your server machine's LAN IP — run `ipconfig` on Windows or `ip addr` on Linux — then update `client.py`:
```python
SERVER_HOST = "192.168.1.10"   # ← your server's LAN IP
```
Allow port `9999` through the server's firewall if needed.

---

## Configuration

| File | Variable | Default | Description |
|---|---|---|---|
| `server.py` | `HOST` | `0.0.0.0` | Listen on all interfaces |
| `server.py` | `PORT` | `9999` | Port to bind to |
| `client.py` | `SERVER_HOST` | `127.0.0.1` | IP of the server machine |
| `client.py` | `SERVER_PORT` | `9999` | Must match server's `PORT` |
| `client.py` | `RECONNECT_DELAY` | `5` | Seconds between retries |

---

## GUI Controls

| Button | Action |
|---|---|
| **▶ Start Listener** | Binds socket and waits for a connection |
| **⏹ Stop** | Closes the session and stops the listener |
| **🗑 Clear** | Clears the output panel |
| **Send ↵ / Enter** | Sends the typed command to the client |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `Address already in use` | Change `PORT` or wait 30s and retry |
| `Connection refused` | Start `server.py` and click Listen *before* running the client |
| Client can't reach server on LAN | Allow port `9999` inbound on server's firewall |
| GUI won't open | Run `pip install customtkinter` |

---

## To Do List

- Encrypt traffic with Python's `ssl` module
- Support multiple clients with `asyncio`
- Add password authentication before accepting a session
- Build a signature-based IDS with Scapy to detect traffic like this

---

## License

For educational purposes only. Do not use without authorization.
