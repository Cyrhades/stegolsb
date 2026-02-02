import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
import threading
import logging
import queue
from stegolsb_backend import LSB, backend_logger

class StegoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("StegoLSB GUI")
        self.root.geometry("800x600")

        # Configure logging to output to GUI
        self.log_queue = queue.Queue()
        self.queue_handler = QueueHandler(self.log_queue)
        self.queue_handler.setFormatter(logging.Formatter('%(message)s'))
        backend_logger.addHandler(self.queue_handler)
        
        # Styles
        style = ttk.Style()
        style.theme_use('clam')

        # Main Layout
        main_frame = ttk.Frame(root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # File Selection
        file_frame = ttk.Labelframe(main_frame, text="Image Selection", padding="5")
        file_frame.pack(fill=tk.X, pady=5)
        
        self.file_path_var = tk.StringVar()
        ttk.Entry(file_frame, textvariable=self.file_path_var, width=50).pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        ttk.Button(file_frame, text="Browse...", command=self.browse_file).pack(side=tk.LEFT, padx=5)

        # Tabs for Modes
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=5)

        self.setup_extract_tab()
        self.setup_bruteforce_tab()

        # Output Area
        output_frame = ttk.Labelframe(main_frame, text="Output / Logs", padding="5")
        output_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.output_text = scrolledtext.ScrolledText(output_frame, height=10)
        self.output_text.pack(fill=tk.BOTH, expand=True)

        # Status Bar
        self.status_var = tk.StringVar(value="Ready")
        self.status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

        # Periodic check for logs
        self.root.after(100, self.check_queue)

    def setup_extract_tab(self):
        extract_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(extract_frame, text="Extract")

        # Grid layout for options
        options_grid = ttk.LabelFrame(extract_frame, text="Parameters", padding="5")
        options_grid.pack(fill=tk.X, pady=5)

        # Bits
        ttk.Label(options_grid, text="Bits (comma sep, e.g. 0,1):").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.ext_bits_var = tk.StringVar(value="0")
        ttk.Entry(options_grid, textvariable=self.ext_bits_var).grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)

        # Channels
        ttk.Label(options_grid, text="Channels (e.g. RGB):").grid(row=0, column=2, sticky=tk.W, padx=5, pady=2)
        self.ext_channels_var = tk.StringVar(value="RGB")
        ttk.Entry(options_grid, textvariable=self.ext_channels_var).grid(row=0, column=3, sticky=tk.W, padx=5, pady=2)

        # Columns
        ttk.Label(options_grid, text="Col Step:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.ext_colstep_var = tk.IntVar(value=1)
        ttk.Entry(options_grid, textvariable=self.ext_colstep_var).grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)

        # Rows
        ttk.Label(options_grid, text="Row Step:").grid(row=1, column=2, sticky=tk.W, padx=5, pady=2)
        self.ext_rowstep_var = tk.IntVar(value=1)
        ttk.Entry(options_grid, textvariable=self.ext_rowstep_var).grid(row=1, column=3, sticky=tk.W, padx=5, pady=2)

        # Columns (Limit)
        ttk.Label(options_grid, text="Columns (Limit):").grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
        self.ext_cols_var = tk.StringVar(value="")
        ttk.Entry(options_grid, textvariable=self.ext_cols_var).grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)

        # Rows (Limit)
        ttk.Label(options_grid, text="Rows (Limit):").grid(row=2, column=2, sticky=tk.W, padx=5, pady=2)
        self.ext_rows_var = tk.StringVar(value="")
        ttk.Entry(options_grid, textvariable=self.ext_rows_var).grid(row=2, column=3, sticky=tk.W, padx=5, pady=2)

        # Action Button
        ttk.Button(extract_frame, text="Run Extraction", command=self.run_extract).pack(pady=10)

    def setup_bruteforce_tab(self):
        bf_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(bf_frame, text="Bruteforce")

        options_grid = ttk.LabelFrame(bf_frame, text="Parameters", padding="5")
        options_grid.pack(fill=tk.X, pady=5)

        # Checkboxes for what to bruteforce
        self.bf_bits_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_grid, text="Bruteforce Bits", variable=self.bf_bits_var).grid(row=0, column=0, padx=5, pady=2)

        self.bf_channels_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_grid, text="Bruteforce Channels", variable=self.bf_channels_var).grid(row=0, column=1, padx=5, pady=2)

        # Max Step
        ttk.Label(options_grid, text="Max Step:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.bf_maxstep_var = tk.IntVar(value=2)
        ttk.Entry(options_grid, textvariable=self.bf_maxstep_var).grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Min Chars
        ttk.Label(options_grid, text="Min String Len:").grid(row=1, column=2, sticky=tk.W, padx=5, pady=2)
        self.bf_nchars_var = tk.IntVar(value=16)
        ttk.Entry(options_grid, textvariable=self.bf_nchars_var).grid(row=1, column=3, sticky=tk.W, padx=5, pady=2)

        # Columns (Limit)
        ttk.Label(options_grid, text="Columns (Limit):").grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
        self.bf_cols_var = tk.StringVar(value="128")
        ttk.Entry(options_grid, textvariable=self.bf_cols_var).grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)

        # Rows (Limit)
        ttk.Label(options_grid, text="Rows (Limit):").grid(row=2, column=2, sticky=tk.W, padx=5, pady=2)
        self.bf_rows_var = tk.StringVar(value="1")
        ttk.Entry(options_grid, textvariable=self.bf_rows_var).grid(row=2, column=3, sticky=tk.W, padx=5, pady=2)

        # Progress Bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(bf_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=5)

        btn_frame = ttk.Frame(bf_frame)
        btn_frame.pack(pady=10)
        
        self.bf_run_btn = ttk.Button(btn_frame, text="Run Bruteforce", command=self.run_bruteforce)
        self.bf_run_btn.pack(side=tk.LEFT, padx=5)
        
        self.bf_stop_btn = ttk.Button(btn_frame, text="Stop", command=self.stop_bruteforce, state=tk.DISABLED)
        self.bf_stop_btn.pack(side=tk.LEFT, padx=5)

    def browse_file(self):
        filename = filedialog.askopenfilename(filetypes=[("Images", "*.png;*.jpg;*.jpeg;*.bmp"), ("All Files", "*.*")])
        if filename:
            self.file_path_var.set(filename)

    def log(self, message):
        self.output_text.insert(tk.END, message + "\n")
        self.output_text.see(tk.END)

    def check_queue(self):
        while True:
            try:
                msg = self.log_queue.get_nowait()
                if isinstance(msg, dict) and 'progress' in msg:
                    # Message is a progress update
                    current = msg['progress']
                    total = msg['total']
                    perc = (current / total) * 100
                    self.progress_var.set(perc)
                else:
                    self.log(msg)
            except queue.Empty:
                break
        self.root.after(100, self.check_queue)

    def run_extract(self):
        path = self.file_path_var.get()
        if not path:
            messagebox.showerror("Error", "Please select an image first.")
            return

        bits_str = self.ext_bits_var.get()
        channels = self.ext_channels_var.get()
        try:
            bits = [int(b.strip()) for b in bits_str.split(',')]
            colstep = self.ext_colstep_var.get()
            rowstep = self.ext_rowstep_var.get()
        except ValueError:
            messagebox.showerror("Error", "Invalid parameters.")
            return

        cols_val = self.ext_cols_var.get().strip()
        rows_val = self.ext_rows_var.get().strip()
        cols = int(cols_val) if cols_val else None
        rows = int(rows_val) if rows_val else None

        self.status_var.set("Extracting...")
        self.output_text.delete(1.0, tk.END)
        self.log(f"--- Starting Extraction on {path} ---")

        def task():
            try:
                stego = LSB(path)
                stego.extract(bits=bits, channels=channels, colstep=colstep, rowstep=rowstep, cols=cols, rows=rows)
                self.log_queue.put("\n[Extraction Result]:")
                # Limit output size to prevent lag if huge
                data_preview = stego.data[:2000] + ("..." if len(stego.data) > 2000 else "")
                self.log_queue.put(data_preview)
                self.log_queue.put(f"\n[Total Length]: {len(stego.data)} characters")
            except Exception as e:
                self.log_queue.put(f"Error: {e}")
            finally:
                self.root.after(0, lambda: self.status_var.set("Ready"))

        threading.Thread(target=task, daemon=True).start()

    def stop_bruteforce(self):
        if hasattr(self, 'stop_event'):
            self.stop_event.set()
            self.log("Stopping bruteforce...")

    def run_bruteforce(self):
        path = self.file_path_var.get()
        if not path:
            messagebox.showerror("Error", "Please select an image first.")
            return

        bf_bits = self.bf_bits_var.get()
        bf_channels = self.bf_channels_var.get()
        maxstep = self.bf_maxstep_var.get()
        nchars = self.bf_nchars_var.get()
        
        cols_val = self.bf_cols_var.get().strip()
        rows_val = self.bf_rows_var.get().strip()
        cols = int(cols_val) if cols_val else None
        rows = int(rows_val) if rows_val else None

        self.status_var.set("Bruteforcing...")
        self.output_text.delete(1.0, tk.END)
        self.log(f"--- Starting Bruteforce on {path} ---")
        
        self.stop_event = threading.Event()
        self.bf_run_btn.config(state=tk.DISABLED)
        self.bf_stop_btn.config(state=tk.NORMAL)
        self.progress_var.set(0)

        def progress_handler(current, total):
            self.log_queue.put({'progress': current, 'total': total})

        def task():
            try:
                stego = LSB(path)
                stego.bruteforce(bits=bf_bits, channels=bf_channels, nchars=nchars, maxstep=maxstep, 
                                 stop_event=self.stop_event, cols=cols, rows=rows,
                                 progress_callback=progress_handler)
                self.log_queue.put("\n--- Bruteforce Finished ---")
                self.log_queue.put({'progress': 100, 'total': 100}) # Force full bar
            except Exception as e:
                self.log_queue.put(f"Error: {e}")
            finally:
                self.root.after(0, lambda: self.status_var.set("Ready"))
                self.root.after(0, lambda: self.bf_run_btn.config(state=tk.NORMAL))
                self.root.after(0, lambda: self.bf_stop_btn.config(state=tk.DISABLED))

        threading.Thread(target=task, daemon=True).start()

class QueueHandler(logging.Handler):
    def __init__(self, log_queue):
        super().__init__()
        self.log_queue = log_queue

    def emit(self, record):
        msg = self.format(record)
        self.log_queue.put(msg)

if __name__ == "__main__":
    root = tk.Tk()
    app = StegoGUI(root)
    root.mainloop()
