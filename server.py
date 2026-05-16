"""
Reverse Shell SERVER (Listener)
================================
Run this on YOUR machine first. It:
  1. Opens a TCP socket and listens for incoming connections
  2. Once a client connects, you can send shell commands through the UI
  3. The client executes those commands and sends back the output

Networking concepts used:
  - socket()       : creates a communication endpoint
  - bind()         : ties the socket to an IP + port on THIS machine
  - listen()       : puts the socket in "waiting" mode
  - accept()       : blocks until a client connects, returns a new socket
  - send() / recv(): send bytes / receive bytes over the connection
  - threading      : keeps the UI responsive while waiting for data
"""

import socket
import threading
import customtkinter as ctk
from datetime import datetime


# ──────────────────────────────────────────────
#  NETWORKING LAYER
# ──────────────────────────────────────────────

HOST = "0.0.0.0"   # Listen on all available network interfaces
PORT = 9999         # Any unused port above 1024 works fine
BUFFER = 4096       # Max bytes to read per recv() call


class ReverseShellServer:
    """Manages the raw socket logic, completely separate from the UI."""

    def __init__(self, on_output, on_status):
        self.on_output = on_output      # callback → write text to UI terminal
        self.on_status = on_status      # callback → update status bar
        self.server_sock = None         # the listening socket
        self.client_sock = None         # the connected client socket
        self.client_addr = None
        self.running = False

    # ---------- start listening ----------
    def start(self):
        """Create socket, bind, listen — then wait for a client in a thread."""
        # AF_INET  = IPv4 address family
        # SOCK_STREAM = TCP (reliable, ordered, connection-based)
        self.server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        # SO_REUSEADDR lets us restart the server quickly without
        # hitting "Address already in use" errors.
        self.server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        self.server_sock.bind((HOST, PORT))
        self.server_sock.listen(1)          # backlog=1: only one client at a time
        self.running = True
        self.on_status(f"Listening on {HOST}:{PORT} …")

        # Run accept() in a background thread so the UI doesn't freeze
        threading.Thread(target=self._accept_loop, daemon=True).start()

    # ---------- wait for client ----------
    def _accept_loop(self):
        try:
            # accept() BLOCKS here until someone connects
            self.client_sock, self.client_addr = self.server_sock.accept()
            self.on_status(f"✅ Connected: {self.client_addr[0]}:{self.client_addr[1]}")
            self.on_output(f"[+] Shell session opened with {self.client_addr}\n")
            # Now start reading output from the client
            self._receive_loop()
        except OSError:
            pass    # socket was closed intentionally

    # ---------- read output from client ----------
    def _receive_loop(self):
        while self.running and self.client_sock:
            try:
                # recv() blocks until data arrives or the connection drops
                data = self.client_sock.recv(BUFFER)
                if not data:
                    # Empty bytes means the client disconnected gracefully
                    self.on_output("\n[!] Client disconnected.\n")
                    self.on_status("❌ Disconnected")
                    break
                # Decode bytes → string and pass to the UI
                self.on_output(data.decode(errors="replace"))
            except Exception as e:
                self.on_output(f"\n[!] Connection error: {e}\n")
                self.on_status("❌ Error")
                break

    # ---------- send a command ----------
    def send_command(self, cmd: str):
        """Encode the command string as bytes and send it over TCP."""
        if not self.client_sock:
            self.on_output("[!] No client connected yet.\n")
            return
        try:
            # TCP is a byte stream — we must encode our string
            self.client_sock.send((cmd + "\n").encode())
        except Exception as e:
            self.on_output(f"[!] Send error: {e}\n")

    # ---------- stop everything ----------
    def stop(self):
        self.running = False
        if self.client_sock:
            self.client_sock.close()
        if self.server_sock:
            self.server_sock.close()


# ──────────────────────────────────────────────
#  UI LAYER  (CustomTkinter)
# ──────────────────────────────────────────────

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class ServerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🐚 Reverse Shell — Server / Listener")
        self.geometry("900x650")
        self.configure(fg_color="#0d1117")
        self.resizable(True, True)

        self._build_ui()
        self.server = ReverseShellServer(
            on_output=self._append_output,
            on_status=self._set_status,
        )

        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ── layout ──────────────────────────────
    def _build_ui(self):
        # ── title bar ──
        title_bar = ctk.CTkFrame(self, fg_color="#161b22", height=50, corner_radius=0)
        title_bar.pack(fill="x", side="top")
        ctk.CTkLabel(
            title_bar, text="  🐚  REVERSE SHELL  ·  SERVER",
            font=ctk.CTkFont("Courier New", 15, "bold"),
            text_color="#58a6ff",
        ).pack(side="left", padx=16, pady=10)

        self.status_label = ctk.CTkLabel(
            title_bar, text="● Idle",
            font=ctk.CTkFont("Courier New", 12),
            text_color="#8b949e",
        )
        self.status_label.pack(side="right", padx=16)

        # ── terminal output ──
        term_frame = ctk.CTkFrame(self, fg_color="#0d1117", corner_radius=0)
        term_frame.pack(fill="both", expand=True, padx=10, pady=(10, 0))

        ctk.CTkLabel(
            term_frame,
            text="OUTPUT",
            font=ctk.CTkFont("Courier New", 10, "bold"),
            text_color="#30363d",
        ).pack(anchor="w", padx=4)

        self.output_box = ctk.CTkTextbox(
            term_frame,
            font=ctk.CTkFont("Courier New", 13),
            fg_color="#010409",
            text_color="#c9d1d9",
            wrap="word",
            border_color="#21262d",
            border_width=1,
            scrollbar_button_color="#21262d",
        )
        self.output_box.pack(fill="both", expand=True, padx=4, pady=4)
        self.output_box.configure(state="disabled")

        # ── command input row ──
        input_frame = ctk.CTkFrame(self, fg_color="#161b22", height=56, corner_radius=0)
        input_frame.pack(fill="x", side="bottom")
        input_frame.pack_propagate(False)

        self.prompt_label = ctk.CTkLabel(
            input_frame,
            text="shell> ",
            font=ctk.CTkFont("Courier New", 14, "bold"),
            text_color="#3fb950",
        )
        self.prompt_label.pack(side="left", padx=(12, 0), pady=12)

        self.cmd_entry = ctk.CTkEntry(
            input_frame,
            font=ctk.CTkFont("Courier New", 14),
            fg_color="#0d1117",
            text_color="#c9d1d9",
            border_color="#30363d",
            placeholder_text="type command and press Enter …",
            placeholder_text_color="#484f58",
        )
        self.cmd_entry.pack(side="left", fill="x", expand=True, padx=8, pady=10)
        self.cmd_entry.bind("<Return>", self._on_send)

        self.send_btn = ctk.CTkButton(
            input_frame,
            text="Send ↵",
            font=ctk.CTkFont("Courier New", 13, "bold"),
            fg_color="#1f6feb",
            hover_color="#388bfd",
            width=90,
            command=self._on_send,
        )
        self.send_btn.pack(side="left", padx=(0, 6), pady=10)

        # ── control buttons ──
        ctrl_frame = ctk.CTkFrame(self, fg_color="#0d1117", corner_radius=0)
        ctrl_frame.pack(fill="x", side="bottom", padx=10)

        ctk.CTkButton(
            ctrl_frame, text="▶  Start Listener",
            font=ctk.CTkFont("Courier New", 12, "bold"),
            fg_color="#238636", hover_color="#2ea043",
            command=self._on_start,
        ).pack(side="left", padx=4, pady=6)

        ctk.CTkButton(
            ctrl_frame, text="⏹  Stop",
            font=ctk.CTkFont("Courier New", 12, "bold"),
            fg_color="#6e7681", hover_color="#8b949e",
            command=self._on_stop,
        ).pack(side="left", padx=4, pady=6)

        ctk.CTkButton(
            ctrl_frame, text="🗑  Clear",
            font=ctk.CTkFont("Courier New", 12, "bold"),
            fg_color="#21262d", hover_color="#30363d",
            command=self._clear,
        ).pack(side="left", padx=4, pady=6)

        self.info_label = ctk.CTkLabel(
            ctrl_frame,
            text=f"HOST {HOST}  PORT {PORT}",
            font=ctk.CTkFont("Courier New", 11),
            text_color="#484f58",
        )
        self.info_label.pack(side="right", padx=12)

    # ── callbacks ────────────────────────────
    def _on_start(self):
        self._append_output(f"[*] Starting listener — {datetime.now():%H:%M:%S}\n")
        self._append_output(f"[*] Waiting on port {PORT} …\n")
        try:
            self.server.start()
        except Exception as e:
            self._append_output(f"[!] Could not start: {e}\n")

    def _on_stop(self):
        self.server.stop()
        self._set_status("● Idle")
        self._append_output("[*] Listener stopped.\n")

    def _on_send(self, _event=None):
        cmd = self.cmd_entry.get().strip()
        if not cmd:
            return
        timestamp = datetime.now().strftime("%H:%M:%S")
        self._append_output(f"\n[{timestamp}] shell> {cmd}\n")
        self.server.send_command(cmd)
        self.cmd_entry.delete(0, "end")

    def _clear(self):
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
        self.output_box.configure(state="disabled")

    # ── thread-safe UI helpers ────────────────
    def _append_output(self, text: str):
        """Called from background thread — use after() to touch the UI safely."""
        self.after(0, self.__write, text)

    def __write(self, text: str):
        self.output_box.configure(state="normal")
        self.output_box.insert("end", text)
        self.output_box.see("end")             # auto-scroll
        self.output_box.configure(state="disabled")

    def _set_status(self, text: str):
        self.after(0, lambda: self.status_label.configure(text=text))

    def _on_close(self):
        self.server.stop()
        self.destroy()


# ──────────────────────────────────────────────
#  ENTRY POINT
# ──────────────────────────────────────────────
if __name__ == "__main__":
    app = ServerApp()
    app.mainloop()
