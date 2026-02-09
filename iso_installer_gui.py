import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import os
import sys
import threading

# ---------- Config ----------
BG = "#121212"
FG = "#EAEAEA"
BTN_BG = "#1F1F1F"
BTN_ACTIVE = "#333333"
ENTRY_BG = "#1A1A1A"
ACCENT = "#4CAF50"

def log(msg):
    status_text.set(msg)
    root.update_idletasks()

def install_iso(iso_path, setup_filename):
    if not os.path.exists(iso_path):
        messagebox.showerror("Error", "ISO file not found.")
        return

    is_windows = sys.platform == "win32"
    mount_point = "Z:\\" if is_windows else "/mnt/iso"

    try:
        log("Mounting ISO...")

        if is_windows:
            subprocess.run(
                ["powershell", "-Command", f"Mount-DiskImage -ImagePath '{iso_path}'"],
                check=True
            )

            result = subprocess.run(
                [
                    "powershell",
                    "-Command",
                    f"(Get-DiskImage -ImagePath '{iso_path}' | Get-Volume).DriveLetter"
                ],
                capture_output=True,
                text=True,
                check=True
            )

            drive_letter = result.stdout.strip()
            if not drive_letter:
                raise RuntimeError("Could not determine drive letter.")

            installer_path = f"{drive_letter}:\\{setup_filename}"

        else:
            os.makedirs(mount_point, exist_ok=True)
            subprocess.run(["mount", "-o", "loop", iso_path, mount_point], check=True)
            installer_path = os.path.join(mount_point, setup_filename)

        if not os.path.exists(installer_path):
            raise FileNotFoundError(f"Installer not found:\n{installer_path}")

        log("Running installer...")
        subprocess.run([installer_path], check=True)

        messagebox.showinfo("Success", "Installation completed.")

    except Exception as e:
        messagebox.showerror("Error", str(e))

    finally:
        try:
            log("Unmounting ISO...")
            if is_windows:
                subprocess.run(
                    ["powershell", "-Command", f"Dismount-DiskImage -ImagePath '{iso_path}'"],
                    check=True
                )
            else:
                subprocess.run(["umount", mount_point], check=True)
                os.rmdir(mount_point)
        except Exception:
            pass

        log("Done.")

def start_install():
    iso_path = iso_entry.get()
    setup_filename = setup_entry.get()

    if not iso_path or not setup_filename:
        messagebox.showwarning("Missing Info", "Please select an ISO and installer file.")
        return

    threading.Thread(
        target=install_iso,
        args=(iso_path, setup_filename),
        daemon=True
    ).start()

def browse_iso():
    path = filedialog.askopenfilename(
        title="Select ISO",
        filetypes=[("ISO files", "*.iso")]
    )
    if path:
        iso_entry.delete(0, tk.END)
        iso_entry.insert(0, path)

# ---------- GUI ----------

root = tk.Tk()
root.title("Shaftys ISO Installer")
root.geometry("520x250")
root.resizable(False, False)
root.configure(bg=BG)

def styled_button(parent, text, command):
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=BTN_BG,
        fg=FG,
        activebackground=BTN_ACTIVE,
        activeforeground=FG,
        relief="flat",
        padx=10,
        pady=5
    )

tk.Label(root, text="ISO File", bg=BG, fg=FG).pack(pady=(15, 0))

iso_entry = tk.Entry(
    root,
    width=62,
    bg=ENTRY_BG,
    fg=FG,
    insertbackground=FG,
    relief="flat"
)
iso_entry.pack(pady=5)

styled_button(root, "Browse ISO", browse_iso).pack(pady=5)

tk.Label(
    root,
    text="Installer filename inside ISO (e.g. setup.exe)",
    bg=BG,
    fg=FG
).pack(pady=(10, 0))

setup_entry = tk.Entry(
    root,
    width=40,
    bg=ENTRY_BG,
    fg=FG,
    insertbackground=FG,
    relief="flat"
)
setup_entry.pack(pady=5)

styled_button(root, "Install", start_install).pack(pady=12)

status_text = tk.StringVar(value="Idle")
tk.Label(
    root,
    textvariable=status_text,
    bg=BG,
    fg=ACCENT
).pack()

root.mainloop()
