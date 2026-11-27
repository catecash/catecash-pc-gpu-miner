"""Windows GUI and worker launcher for the Catecash OpenCL miner."""

import json
import os
from pathlib import Path
import queue
import re
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from preflight import NETWORKS
from template_work import payout_script

ROOT = Path(__file__).resolve().parent
SOLVER = ROOT / "sa-solver.exe"
HELPER = (ROOT.parent if getattr(sys, "frozen", False) else ROOT) / "catecash-template-helper.exe"
DEVICE = re.compile(r"^\s*ID (\d+): (.+)$")


def worker_command(script, args):
    if getattr(sys, "frozen", False):
        return [str(ROOT.parent / "CatecashWorker.exe"), script, *args]
    return [sys.executable, str(ROOT / script), *args]


def main():
    MinerApp().run()


class MinerApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Catecash PC GPU Miner")
        self.root.geometry("820x650")
        self.process = None
        self.events = queue.Queue()
        self.devices = []
        self.config_path = Path(os.environ.get("APPDATA", str(Path.home()))) / "CatecashMiner" / "settings.json"
        config = self.load_config()
        self.network = tk.StringVar(value=config.get("network", "catecash-devnet"))
        self.rpc_url = tk.StringVar(value=config.get("rpc_url", "http://127.0.0.1:34342"))
        self.cookie = tk.StringVar(value=config.get("cookie", ""))
        self.payout_address = tk.StringVar(value=config.get("payout_address", ""))
        self.device = tk.StringVar(value=config.get("device", ""))
        self.duty = tk.IntVar(value=config.get("duty", 50))
        self.status = tk.StringVar(value="Ready")
        self.keep_latest_in_view = tk.BooleanVar(value=config.get("keep_latest_in_view", True))
        self.build()
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.after(100, self.poll_events)
        self.refresh_devices()

    def load_config(self):
        try:
            return json.loads(self.config_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def save_config(self):
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.config_path.write_text(json.dumps({
            "network": self.network.get(), "rpc_url": self.rpc_url.get().strip(),
            "cookie": self.cookie.get().strip(), "payout_address": self.payout_address.get().strip(),
            "device": self.device.get(), "duty": self.duty.get(),
            "keep_latest_in_view": self.keep_latest_in_view.get(),
        }, indent=2), encoding="utf-8")

    def build(self):
        frame = ttk.Frame(self.root, padding=20)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Catecash PC GPU Miner", font=("Segoe UI", 18, "bold")).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 14))
        ttk.Label(frame, text="Network").grid(row=1, column=0, sticky="w")
        ttk.Combobox(frame, textvariable=self.network, values=sorted(NETWORKS), state="readonly").grid(row=1, column=1, columnspan=2, sticky="ew")
        ttk.Label(frame, text="Node RPC URL").grid(row=2, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.rpc_url).grid(row=2, column=1, columnspan=2, sticky="ew")
        ttk.Label(frame, text="RPC cookie file").grid(row=3, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.cookie).grid(row=3, column=1, sticky="ew")
        ttk.Button(frame, text="Browse", command=self.choose_cookie).grid(row=3, column=2, sticky="ew")
        ttk.Label(frame, text="GPU").grid(row=4, column=0, sticky="w")
        self.gpu_box = ttk.Combobox(frame, textvariable=self.device, state="readonly")
        self.gpu_box.grid(row=4, column=1, sticky="ew")
        ttk.Button(frame, text="Refresh GPUs", command=self.refresh_devices).grid(row=4, column=2, sticky="ew")
        ttk.Label(frame, text="GPU duty cycle").grid(row=5, column=0, sticky="w")
        ttk.Scale(frame, from_=10, to=100, variable=self.duty, orient="horizontal").grid(row=5, column=1, sticky="ew")
        ttk.Label(frame, textvariable=self.duty).grid(row=5, column=2, sticky="w")
        ttk.Label(frame, text="Payout override").grid(row=6, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.payout_address).grid(row=6, column=1, columnspan=2, sticky="ew")
        ttk.Label(frame, text="Optional. Leave blank to use the node's payout address. Override requires catecash-template-helper.exe.", wraplength=740).grid(row=7, column=0, columnspan=3, sticky="w", pady=(4, 8))
        buttons = ttk.Frame(frame)
        buttons.grid(row=8, column=0, columnspan=3, sticky="ew", pady=8)
        self.test_button = ttk.Button(buttons, text="Test RPC", command=lambda: self.launch("preflight.py"))
        self.test_button.pack(side="left")
        self.start_button = ttk.Button(buttons, text="Start Mining", command=lambda: self.launch("solo.py"))
        self.start_button.pack(side="left", padx=8)
        self.stop_button = ttk.Button(buttons, text="Stop", command=self.stop, state="disabled")
        self.stop_button.pack(side="left")
        ttk.Button(buttons, text="Save Settings", command=self.save_settings).pack(side="left", padx=8)
        ttk.Label(buttons, textvariable=self.status).pack(side="right")
        ttk.Checkbutton(frame, text="Keep latest in view", variable=self.keep_latest_in_view,
                        command=self.update_log_view).grid(row=9, column=0, columnspan=3, sticky="w")
        self.log = scrolledtext.ScrolledText(frame, state="disabled", height=18, font=("Consolas", 10))
        self.log.grid(row=10, column=0, columnspan=3, sticky="nsew")
        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(10, weight=1)
        for row in (1, 2, 3, 4, 5, 6):
            frame.rowconfigure(row, pad=7)

    def append(self, line):
        self.log.configure(state="normal")
        if not self.keep_latest_in_view.get():
            self.log.mark_set("view_anchor", "@0,0")
            self.log.mark_gravity("view_anchor", tk.RIGHT)
        self.log.insert("1.0", line + "\n")
        if int(self.log.index("end-1c").split(".")[0]) > 600:
            self.log.delete("601.0", "end")
        if self.keep_latest_in_view.get():
            self.log.see("1.0")
        else:
            self.log.yview("view_anchor")
            self.log.mark_unset("view_anchor")
        self.log.configure(state="disabled")

    def update_log_view(self):
        if self.keep_latest_in_view.get():
            self.log.see("1.0")

    def save_settings(self):
        try:
            self.save_config()
        except OSError as error:
            messagebox.showerror("Could not save settings", str(error))
            return
        self.status.set("Settings saved")

    def choose_cookie(self):
        path = filedialog.askopenfilename(title="Select the Zebra RPC cookie", filetypes=[("All files", "*.*")])
        if path:
            self.cookie.set(path)

    def refresh_devices(self):
        if not SOLVER.is_file():
            self.append("sa-solver.exe is missing from the application folder.")
            return
        try:
            result = subprocess.run([str(SOLVER), "--list"], capture_output=True, text=True, timeout=20, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except (OSError, subprocess.TimeoutExpired) as error:
            self.append(f"GPU discovery failed: {error}")
            return
        self.devices = [(int(match[1]), match[2]) for line in result.stdout.splitlines() if (match := DEVICE.match(line))]
        options = [f"{index}: {name}" for index, name in self.devices]
        self.gpu_box.configure(values=options)
        if options:
            if self.device.get() not in options:
                self.device.set(options[0])
            self.append(f"Found {len(options)} OpenCL GPU(s).")
        else:
            self.device.set("")
            self.append("No OpenCL GPU found. Install the NVIDIA or AMD graphics driver and refresh.")
            if result.stderr.strip():
                self.append(result.stderr.strip())

    def launch(self, script):
        if self.process and self.process.poll() is None:
            return
        if script == "solo.py" and not self.device.get():
            messagebox.showerror("No GPU", "Select an OpenCL GPU before mining.")
            return
        url = self.rpc_url.get().strip()
        if not url:
            messagebox.showerror("RPC URL required", "Enter the Catecash Zebra RPC URL.")
            return
        payout_address = self.payout_address.get().strip()
        if payout_address:
            try:
                payout_script(payout_address, self.network.get())
            except ValueError as error:
                messagebox.showerror("Invalid payout override", str(error))
                return
            if not HELPER.is_file():
                messagebox.showerror("Payout override unavailable",
                                     "Place catecash-template-helper.exe beside the miner app to use a payout override.")
                return
        args = ["--rpc-url", url, "--network", self.network.get()]
        if self.cookie.get().strip():
            args += ["--cookie-file", self.cookie.get().strip()]
        if payout_address:
            args += ["--payout-address", payout_address]
        if script == "solo.py":
            args += ["--device", self.device.get().split(":", 1)[0], "--intensity", str(int(self.duty.get()))]
        try:
            self.save_config()
            self.process = subprocess.Popen(worker_command(script, args), cwd=ROOT,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except OSError as error:
            messagebox.showerror("Could not start", str(error))
            return
        self.status.set("Mining" if script == "solo.py" else "Checking RPC")
        self.test_button.configure(state="disabled")
        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        process = self.process
        threading.Thread(target=self.read_output, args=(process,), daemon=True).start()

    def read_output(self, process):
        for line in process.stdout:
            self.events.put(("log", line.rstrip()))
        self.events.put(("done", process.wait()))

    def poll_events(self):
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "log":
                    self.append(value)
                    if "Accepted block at height" in value:
                        self.status.set("Block accepted")
                else:
                    self.status.set("Stopped" if value else "Ready")
                    self.test_button.configure(state="normal")
                    self.start_button.configure(state="normal")
                    self.stop_button.configure(state="disabled")
        except queue.Empty:
            pass
        self.root.after(100, self.poll_events)

    def stop(self):
        if self.process and self.process.poll() is None:
            self.status.set("Stopping")
            if os.name == "nt":
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(self.process.pid)],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), check=False)
            else:
                self.process.terminate()

    def close(self):
        try:
            self.save_config()
        except OSError as error:
            messagebox.showerror("Could not save settings", str(error))
            return
        self.stop()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    main()
