import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image
from PIL.ExifTags import TAGS
import PyPDF2
import hashlib
import re
import os
from datetime import datetime

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class ForensicMonolith(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("CYBER-FORENSICS | Unified Intelligence Dashboard")
        self.geometry("1100x850")

        # Layout: Sidebar (Control) and Main (Reporting)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR CONTROLS ---
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        self.logo = ctk.CTkLabel(self.sidebar, text="DEEP ANALYZER", font=("Orbitron", 20, "bold"), text_color="#3b8ed0")
        self.logo.pack(pady=30)

        self.btn_scan = ctk.CTkButton(self.sidebar, text="🔍 Import Evidence", command=self.open_file, height=40)
        self.btn_scan.pack(pady=10, padx=20)

        self.btn_save = ctk.CTkButton(self.sidebar, text="💾 Export Report", fg_color="transparent", border_width=1, command=self.export_report)
        self.btn_save.pack(pady=10, padx=20)

        # Threat Status Indicator
        self.status_frame = ctk.CTkFrame(self.sidebar, fg_color="#1a1a1a", corner_radius=10)
        self.status_frame.pack(side="bottom", fill="x", pady=30, padx=20)
        self.risk_indicator = ctk.CTkLabel(self.status_frame, text="ANALYSIS: IDLE", font=("Consolas", 12))
        self.risk_indicator.pack(pady=10)

        # --- UNIFIED MAIN AREA ---
        self.main_area = ctk.CTkFrame(self, fg_color="transparent")
        self.main_area.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(1, weight=1)

        self.header = ctk.CTkLabel(self.main_area, text="Unified Forensic Report", font=("Roboto", 24, "bold"))
        self.header.grid(row=0, column=0, sticky="w", pady=(0, 20))

        # The Consolidated Scrollable Report
        self.report_display = ctk.CTkTextbox(self.main_area, font=("Consolas", 13), border_width=1, border_color="#333333")
        self.report_display.grid(row=1, column=0, sticky="nsew")
        
        self.log_event("Console Ready. Awaiting File...")

    def log_event(self, msg):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.report_display.insert("end", f"[{timestamp}] {msg}\n")

    def open_file(self):
        path = filedialog.askopenfilename()
        if not path: return
        
        self.report_display.delete("0.0", "end")
        self.risk_indicator.configure(text="ANALYZING...", text_color="yellow")
        
        filename = os.path.basename(path)
        file_bytes = open(path, 'rb').read()
        
        # --- SECTION 1: INTEGRITY & SUMMARY ---
        self.report_display.insert("end", f"╔════════════════════════════════════════════════════════════╗\n")
        self.report_display.insert("end", f"║ SOURCE FILE: {filename:45} ║\n")
        self.report_display.insert("end", f"╚════════════════════════════════════════════════════════════╝\n\n")
        
        sha256 = hashlib.sha256(file_bytes).hexdigest()
        self.report_display.insert("end", f"[+] FILE INTEGRITY (SHA-256): {sha256}\n")
        self.report_display.insert("end", f"[+] FILE SIZE: {len(file_bytes)} bytes\n\n")

        # --- SECTION 2: METADATA DETAILS ---
        self.report_display.insert("end", f"--- METADATA EXTRACTION ---\n")
        is_risky = False
        
        if path.lower().endswith(('.jpg', '.jpeg', '.png', '.tiff')):
            img = Image.open(path)
            exif = img.getexif()
            if exif:
                for tag, val in exif.items():
                    name = TAGS.get(tag, tag)
                    self.report_display.insert("end", f" > {str(name):25}: {val}\n")
                    if any(x in str(name) for x in ["GPS", "Make", "Model", "Software"]): is_risky = True
            else:
                self.report_display.insert("end", " [!] No EXIF headers found.\n")

        elif path.lower().endswith('.pdf'):
            reader = PyPDF2.PdfReader(path)
            meta = reader.metadata
            if meta:
                for k, v in meta.items(): self.report_display.insert("end", f" > {k:25}: {v}\n")
        
        # --- SECTION 3: BINARY STRINGS (DEEP SCAN) ---
        self.report_display.insert("end", f"\n--- BINARY DATA ANALYSIS (STRINGS) ---\n")
        strings = re.findall(b"[\x20-\x7E]{7,}", file_bytes)
        if strings:
            for s in strings[:30]: # Limit to top 30 interesting strings
                self.report_display.insert("end", f" [FOUND] {s.decode('ascii', errors='ignore')}\n")
        else:
            self.report_display.insert("end", " [!] No printable strings found.\n")

        # Final Status Update
        if is_risky:
            self.risk_indicator.configure(text="RISK: HIGH DETECTED", text_color="#e74c3c")
        else:
            self.risk_indicator.configure(text="RISK: LOW/CLEAN", text_color="#2ecc71")

    def export_report(self):
        save_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text File", "*.txt")])
        if save_path:
            with open(save_path, "w") as f:
                f.write(self.report_display.get("0.0", "end"))
            messagebox.showinfo("Export Success", "Forensic report saved successfully.")

if __name__ == "__main__":
    app = ForensicMonolith()
    app.mainloop()
