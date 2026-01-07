"""
aim_assist_gui.py — Simple Tkinter GUI for AimAssist

Controls:
- Start/Stop assist (runs run_assist in a background thread)
- Mode (color/template)
- Load template file
- Sliders for aim strength, FOV radius, movement cap, template threshold
- Buttons: Calibrate (opens calibration helper), Quick Calibrate (center patch), Toggle active
- Status display

Run: python aim_assist_gui.py
"""
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import time
import os
import json

import aim_assist

SETTINGS_PATH = "gui_settings.json"

class AimAssistGUI:
    def __init__(self, root):
        self.root = root
        root.title("AimAssist — GUI")

        self.params = {
            "mode": "color",
            "template_path": None,
            "aim_strength": aim_assist.DEFAULTS["aim_strength"],
            "fov_radius": aim_assist.DEFAULTS["fov_radius"],
            "movement_cap": aim_assist.DEFAULTS["movement_cap"],
            "frame_delay": aim_assist.DEFAULTS["frame_delay"],
            "debug_window": aim_assist.DEFAULTS["debug_window"],
            "template_threshold": aim_assist.DEFAULTS["template_threshold"],
            "hsv_lower": aim_assist.load_hsv_config()[0].tolist(),
            "hsv_upper": aim_assist.load_hsv_config()[1].tolist(),
            "active": False,
            "running": False,
            "calibrate": False
        }

        self.thread = None

        # Load saved settings (if any)
        self.load_settings()

        # Mode
        tk.Label(root, text="Mode:").grid(row=0, column=0, sticky="w")
        self.mode_var = tk.StringVar(value=self.params["mode"])
        mode_menu = tk.OptionMenu(root, self.mode_var, "color", "template")
        mode_menu.grid(row=0, column=1, sticky="ew")

        # Template loader
        tk.Button(root, text="Load Template", command=self.load_template).grid(row=0, column=2)
        self.template_label = tk.Label(root, text="(none)")
        self.template_label.grid(row=0, column=3, sticky="w")

        # Aim strength
        tk.Label(root, text="Aim strength:").grid(row=1, column=0, sticky="w")
        self.strength_scale = tk.Scale(root, from_=0.0, to=1.0, resolution=0.01, orient=tk.HORIZONTAL)
        self.strength_scale.set(self.params["aim_strength"])
        self.strength_scale.grid(row=1, column=1, columnspan=3, sticky="ew")

        # FOV
        tk.Label(root, text="FOV radius:").grid(row=2, column=0, sticky="w")
        self.fov_scale = tk.Scale(root, from_=50, to=1000, resolution=10, orient=tk.HORIZONTAL)
        self.fov_scale.set(self.params["fov_radius"])
        self.fov_scale.grid(row=2, column=1, columnspan=3, sticky="ew")

        # Movement cap
        tk.Label(root, text="Movement cap:").grid(row=3, column=0, sticky="w")
        self.cap_scale = tk.Scale(root, from_=10, to=1000, resolution=1, orient=tk.HORIZONTAL)
        self.cap_scale.set(self.params["movement_cap"])
        self.cap_scale.grid(row=3, column=1, columnspan=3, sticky="ew")

        # Template threshold
        tk.Label(root, text="Template threshold:").grid(row=4, column=0, sticky="w")
        self.thresh_scale = tk.Scale(root, from_=0.0, to=1.0, resolution=0.01, orient=tk.HORIZONTAL)
        self.thresh_scale.set(self.params["template_threshold"])
        self.thresh_scale.grid(row=4, column=1, columnspan=3, sticky="ew")

        # Buttons
        self.start_btn = tk.Button(root, text="Start Assist", command=self.toggle_assist)
        self.start_btn.grid(row=5, column=0)
        self.toggle_active_btn = tk.Button(root, text="Activate (F1)", command=self.toggle_active)
        self.toggle_active_btn.grid(row=5, column=1)
        tk.Button(root, text="Calibrate (clicks)", command=self.run_calibrate).grid(row=5, column=2)
        tk.Button(root, text="Quick Calibrate (center)", command=self.quick_calibrate).grid(row=5, column=3)
        tk.Button(root, text="Edit Settings", command=self.open_settings_editor).grid(row=5, column=4)

        # Status
        self.status_label = tk.Label(root, text="Stopped", fg="red")
        self.status_label.grid(row=6, column=0, columnspan=5)

        # Poll to update params and status
        self._poll()

    def load_template(self):
        path = filedialog.askopenfilename(title="Select template image", filetypes=[("PNG/JPG", "*.png;*.jpg;*.jpeg;*.bmp")])
        if path:
            self.params["template_path"] = path
            self.template_label.config(text=os.path.basename(path))
            self.save_settings()

    def toggle_assist(self):
        if not self.params["running"]:
            # start
            self.params["running"] = True
            self.thread = aim_assist.start_assist_in_thread(self.params)
            self.start_btn.config(text="Stop Assist")
            self.status_label.config(text="Running (Inactive)", fg="orange")
        else:
            # stop
            self.params["running"] = False
            self.start_btn.config(text="Start Assist")
            self.status_label.config(text="Stopped", fg="red")
        self.save_settings()

    def toggle_active(self):
        # flip active (same as F1)
        self.params["active"] = not self.params.get("active", False)
        self.status_label.config(text=("Running (Active)" if self.params["active"] else "Running (Inactive)"), fg=("green" if self.params["active"] else "orange"))
        self.save_settings()

    def run_calibrate(self):
        # set flag for assist loop to open calibration window; if not running, run a temporary calibration
        if self.params["running"]:
            self.params["calibrate"] = True
            self.save_settings()
        else:
            # run a temporary calibration session and block GUI until done
            def get_frame_direct():
                sct = mss.mss()
                monitor = sct.monitors[1]
                s = sct.grab(monitor)
                img = np.array(s)[:, :, :3]
                return img
            cal = aim_assist.Calibrator()
            cal.run(get_frame_direct)
            # after calibration, reload HSV config
            lower, upper = aim_assist.load_hsv_config()
            self.params["hsv_lower"] = lower.tolist()
            self.params["hsv_upper"] = upper.tolist()
            messagebox.showinfo("Calibration", "Calibration saved (hsv_config.json)")
            self.save_settings()

    def quick_calibrate(self):
        # set a quick-calibrate request; assist loop will handle if running, otherwise do inline like run_calibrate
        if self.params["running"]:
            # toggle debug window to ensure center sampling works
            self.params["calibrate"] = True
            messagebox.showinfo("Quick Calibrate", "Quick calibration will be performed in the debug window (press c to run quick sample).")
            self.save_settings()
        else:
            messagebox.showwarning("Not running", "Start the assist first to use quick calibrate.")

    def open_settings_editor(self):
        top = tk.Toplevel(self.root)
        top.title("Edit Settings (JSON)")
        txt = tk.Text(top, width=80, height=24)
        # prepare editable settings snapshot
        data = {
            "mode": self.params.get("mode"),
            "template_path": self.params.get("template_path"),
            "aim_strength": self.params.get("aim_strength"),
            "fov_radius": self.params.get("fov_radius"),
            "movement_cap": self.params.get("movement_cap"),
            "template_threshold": self.params.get("template_threshold"),
            "debug_window": self.params.get("debug_window"),
            "hsv_lower": self.params.get("hsv_lower"),
            "hsv_upper": self.params.get("hsv_upper"),
            "active": self.params.get("active"),
        }
        txt.insert("1.0", json.dumps(data, indent=2))
        txt.pack(fill=tk.BOTH, expand=True)

        def on_save():
            try:
                new = json.loads(txt.get("1.0", tk.END))
            except Exception as e:
                messagebox.showerror("Invalid JSON", f"Could not parse JSON: {e}")
                return
            # Apply changes safely
            allowed_keys = ["mode", "template_path", "aim_strength", "fov_radius", "movement_cap", "template_threshold", "debug_window", "hsv_lower", "hsv_upper", "active"]
            for k in allowed_keys:
                if k in new:
                    self.params[k] = new[k]
            # reflect changes in UI controls
            try:
                self.mode_var.set(self.params.get("mode"))
                if self.params.get("aim_strength") is not None:
                    self.strength_scale.set(float(self.params.get("aim_strength")))
                if self.params.get("fov_radius") is not None:
                    self.fov_scale.set(int(self.params.get("fov_radius")))
                if self.params.get("movement_cap") is not None:
                    self.cap_scale.set(int(self.params.get("movement_cap")))
                if self.params.get("template_threshold") is not None:
                    self.thresh_scale.set(float(self.params.get("template_threshold")))
                if self.params.get("template_path"):
                    self.template_label.config(text=os.path.basename(self.params.get("template_path")))
            except Exception as e:
                messagebox.showwarning("Apply settings", f"Applied settings but failed to update some UI fields: {e}")

            # persist
            self.save_settings()
            top.destroy()

        btn_frame = tk.Frame(top)
        tk.Button(btn_frame, text="Save", command=on_save).pack(side=tk.LEFT, padx=4, pady=6)
        tk.Button(btn_frame, text="Cancel", command=top.destroy).pack(side=tk.LEFT, padx=4, pady=6)
        btn_frame.pack()

    def on_close(self):
        # Ensure assist stops and settings are saved
        try:
            self.params["running"] = False
            # small delay to let thread stop
            time.sleep(0.15)
        except Exception:
            pass
        try:
            self.save_settings()
        except Exception:
            pass
        try:
            self.root.destroy()
        except Exception:
            pass

    def save_settings(self):
        data = {
            "mode": self.params.get("mode"),
            "template_path": self.params.get("template_path"),
            "aim_strength": self.params.get("aim_strength"),
            "fov_radius": self.params.get("fov_radius"),
            "movement_cap": self.params.get("movement_cap"),
            "template_threshold": self.params.get("template_threshold"),
            "debug_window": self.params.get("debug_window"),
            "hsv_lower": self.params.get("hsv_lower"),
            "hsv_upper": self.params.get("hsv_upper"),
            "active": self.params.get("active"),
        }
        try:
            with open(SETTINGS_PATH, "w") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print("Failed to save settings:", e)

    def load_settings(self):
        if not os.path.exists(SETTINGS_PATH):
            return
        try:
            with open(SETTINGS_PATH, "r") as f:
                data = json.load(f)
        except Exception:
            return
        # apply loaded settings
        if data.get("mode"):
            self.mode_var.set(data.get("mode"))
            self.params["mode"] = data.get("mode")
        if data.get("template_path"):
            self.params["template_path"] = data.get("template_path")
            self.template_label.config(text=os.path.basename(self.params["template_path"]))
        if data.get("aim_strength") is not None:
            self.strength_scale.set(float(data.get("aim_strength")))
            self.params["aim_strength"] = float(data.get("aim_strength"))
        if data.get("fov_radius") is not None:
            self.fov_scale.set(int(data.get("fov_radius")))
            self.params["fov_radius"] = int(data.get("fov_radius"))
        if data.get("movement_cap") is not None:
            self.cap_scale.set(int(data.get("movement_cap")))
            self.params["movement_cap"] = int(data.get("movement_cap"))
        if data.get("template_threshold") is not None:
            self.thresh_scale.set(float(data.get("template_threshold")))
            self.params["template_threshold"] = float(data.get("template_threshold"))
        if data.get("debug_window") is not None:
            self.params["debug_window"] = data.get("debug_window")
        if data.get("hsv_lower"):
            self.params["hsv_lower"] = data.get("hsv_lower")
        if data.get("hsv_upper"):
            self.params["hsv_upper"] = data.get("hsv_upper")
        if data.get("active") is not None:
            self.params["active"] = data.get("active")

    def _poll(self):
        # Update params from GUI controls
        prev = {"mode": self.params["mode"], "aim_strength": self.params["aim_strength"], "fov_radius": self.params["fov_radius"], "movement_cap": self.params["movement_cap"], "template_threshold": self.params["template_threshold"]}
        self.params["mode"] = self.mode_var.get()
        self.params["aim_strength"] = float(self.strength_scale.get())
        self.params["fov_radius"] = int(self.fov_scale.get())
        self.params["movement_cap"] = int(self.cap_scale.get())
        self.params["template_threshold"] = float(self.thresh_scale.get())

        # if values changed, persist them (debounced simple strategy)
        changed = False
        for k in prev:
            if prev[k] != self.params[k]:
                changed = True
                break
        if changed:
            try:
                self.save_settings()
            except Exception:
                pass

        # update status label
        if self.params["running"]:
            if self.params.get("active"):
                self.status_label.config(text="Running (Active)", fg="green")
            else:
                self.status_label.config(text="Running (Inactive)", fg="orange")
        else:
            self.status_label.config(text="Stopped", fg="red")

        self.root.after(200, self._poll)

if __name__ == "__main__":
    try:
        import numpy as np
        import mss
    except Exception as e:
        print("Missing dependency for GUI: make sure numpy and mss are installed.")
        raise
    root = tk.Tk()
    app = AimAssistGUI(root)
    # ensure settings saved on close and the assist is stopped
    def on_close():
        app.on_close()
    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()