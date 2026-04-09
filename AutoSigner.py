# ==========================================
# IMPORTED LIBRARIES
# ==========================================
import tkinter as tk                   # The standard Python library for building Graphical User Interfaces (GUIs)
from tkinter import messagebox, simpledialog, filedialog # Specific pop-up windows from Tkinter
import pyautogui                       # The library that physically takes control of your mouse and keyboard
from pynput import keyboard            # Listens for keyboard presses globally (even when the app is minimized)
import threading                       # Allows us to run tasks in the background without freezing the app
import json                            # Used to format our coordinate data into readable text files
import os                              # Used to interact with your computer's file system (creating folders)
import time                            # Used for countdowns and precise millisecond hardware delays
from PIL import Image, ImageDraw, ImageTk # Pillow: Used for image processing, transparency, and UI logos

class SignatureApp:
    def __init__(self):
        """
        THE CONSTRUCTOR: This runs the exact moment the app is launched. 
        It builds the window, sets up variables, and draws all the buttons and sliders.
        """
        # --- STATE VARIABLES ---
        self.strokes = []              # A master list holding all the lines (strokes) of a signature
        self.current_stroke = []       # A temporary list holding the X,Y coordinates of the line currently being drawn
        self.save_dir = "signatures"   # The name of the folder where we will store the .json files
        self.abort_drawing = False     # The "Kill Switch" flag. If True, the drawing loop stops instantly
        
        # Check if the signatures folder exists; if not, create it
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)

        # --- BUILD THE MAIN WINDOW ---
        self.root = tk.Tk()
        self.root.title("AutoSignerPro")
        self.root.geometry("950x520")  # Default starting width and height
        self.root.minsize(750, 475)    # Prevents the user from squishing the window too small

        # --- GUI CONTROL VARIABLES ---
        # These special Tkinter variables automatically update the app when a slider moves
        self.scale_var = tk.DoubleVar(value=100.0)
        self.speed_var = tk.DoubleVar(value=0.005)
        self.countdown_var = tk.IntVar(value=0)
        self.legacy_mode = tk.BooleanVar(value=False) 

        # --- PANED WINDOW (The draggable layout) ---
        # A PanedWindow allows us to put a draggable divider between the left and right sides of the app
        self.paned_window = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, sashwidth=6, sashrelief=tk.RAISED)
        self.paned_window.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # ==========================================
        # LEFT PANEL: THE SIGNATURE LIST
        # ==========================================
        self.left_frame = tk.Frame(self.paned_window)
        self.paned_window.add(self.left_frame, minsize=150) # minsize prevents it from being dragged out of existence

        tk.Label(self.left_frame, text="Saved Signatures:").pack(anchor=tk.W, padx=5)
        
        # Build the Listbox and attach a scrollbar to it
        self.scrollbar = tk.Scrollbar(self.left_frame)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.listbox = tk.Listbox(self.left_frame, yscrollcommand=self.scrollbar.set)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))
        self.scrollbar.config(command=self.listbox.yview)
        
        # When a user clicks a name in the list, trigger the 'load_selected_signature' function
        self.listbox.bind('<<ListboxSelect>>', self.load_selected_signature)

        # ==========================================
        # RIGHT PANEL: CANVAS & CONTROLS
        # ==========================================
        self.right_frame = tk.Frame(self.paned_window)
        self.paned_window.add(self.right_frame, minsize=450)

        # The status text that tells the user what is happening (e.g., "Drawing in 3...")
        self.status_label = tk.Label(self.right_frame, text="Ready. Draw a signature or load one from the left.", fg="green", font=("Arial", 10, "bold"))
        self.status_label.pack(pady=2)

        # Build the white drawing canvas
        self.canvas = tk.Canvas(self.right_frame, bg='white', relief=tk.SUNKEN, borderwidth=2)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Bind hardware mouse actions to our custom functions
        self.canvas.bind("<ButtonPress-1>", self.start_stroke)   # Mouse button clicked down
        self.canvas.bind("<B1-Motion>", self.record_motion)      # Mouse dragged while clicked
        self.canvas.bind("<ButtonRelease-1>", self.end_stroke)   # Mouse button let go

        # --- CONTROL AREA ---
        control_frame = tk.Frame(self.right_frame)
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        # Top Row: Primary Action Buttons
        action_frame = tk.Frame(control_frame)
        action_frame.pack(side=tk.TOP, fill=tk.X, pady=5)
        
        tk.Button(action_frame, text="Clear", command=self.clear_canvas, width=10).pack(side=tk.LEFT, padx=2)
        tk.Button(action_frame, text="Save as New", command=self.save_signature, width=12).pack(side=tk.LEFT, padx=2)
        tk.Button(action_frame, text="Export to PNG", command=self.export_png, width=12, bg="#e2f0d9").pack(side=tk.LEFT, padx=2)
        tk.Label(action_frame, text="Shortcut: Ctrl+Alt+S | Panic: Shift+Esc", fg="gray").pack(side=tk.RIGHT, padx=5)

        # Bottom Row: Configuration Sliders
        slider_frame = tk.Frame(control_frame)
        slider_frame.pack(side=tk.TOP, fill=tk.X, pady=5)

        # Scale slider is bundled with a tiny 'Reset' button beneath it
        scale_frame = tk.Frame(slider_frame)
        scale_frame.pack(side=tk.LEFT, anchor=tk.N, padx=10)
        tk.Scale(scale_frame, from_=25, to=200, orient=tk.HORIZONTAL, label="Scale (%)", variable=self.scale_var, length=120).pack(side=tk.TOP)
        tk.Button(scale_frame, text="Reset", command=lambda: self.scale_var.set(100.0), font=("Arial", 8), pady=0).pack(side=tk.TOP, pady=(0, 2))

        # Other Sliders and Checkboxes
        tk.Scale(slider_frame, from_=0, to=5, orient=tk.HORIZONTAL, label="Countdown (sec)", variable=self.countdown_var, length=120).pack(side=tk.LEFT, anchor=tk.N, padx=10)
        tk.Scale(slider_frame, from_=0.0, to=0.03, resolution=0.005, orient=tk.HORIZONTAL, label="Drawing Speed", variable=self.speed_var, length=120).pack(side=tk.LEFT, anchor=tk.N, padx=10)
        tk.Checkbutton(slider_frame, text="Legacy App Mode\n(Forces Curve Sync)", variable=self.legacy_mode).pack(side=tk.LEFT, anchor=tk.N, pady=10, padx=10)

        # --- LOGO INTEGRATION ---
        try:
            original_logo = Image.open("logo.png")
            original_logo = original_logo.convert("RGBA") # Enable transparency channel
            
            target_height = 100 
            aspect_ratio = original_logo.width / original_logo.height
            target_width = int(target_height * aspect_ratio)
            
            # Resize image mathematically without losing quality (LANCZOS)
            resample_filter = getattr(Image, 'Resampling', Image).LANCZOS
            resized_logo = original_logo.resize((target_width, target_height), resample_filter)
            
            # Convert to a format Tkinter can display and pack it
            self.logo_img = ImageTk.PhotoImage(resized_logo)
            logo_label = tk.Label(slider_frame, image=self.logo_img, bg=slider_frame.cget("bg"), borderwidth=0)
            logo_label.pack(side=tk.LEFT, anchor=tk.N, padx=(15, 0)) 
        except FileNotFoundError:
            pass # Fail silently if the user hasn't created a logo.png file yet
        except Exception as e:
            print(f"Error loading logo: {e}")

        # --- STARTUP ROUTINES ---
        self.refresh_listbox() # Populate the saved signatures list on startup
        
        # Ensure the app completely shuts down background listeners when the red X is clicked
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Set up global keyboard listeners (works even if you are clicking in a web browser)
        self.listener = keyboard.GlobalHotKeys({
            '<ctrl>+<alt>+s': self.trigger_drawing,
            '<shift>+<esc>': self.trigger_abort
        })
        self.listener.start()

    # ==========================================
    # ACTION FUNCTIONS
    # ==========================================
    def export_png(self):
        """
        Calculates the boundaries of the current drawing and renders it 
        into a cropped, transparent PNG image file.
        """
        if not self.strokes:
            messagebox.showwarning("Warning", "The canvas is empty!")
            return
            
        # Open a standard Save dialog box
        filepath = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png")],
            title="Export Signature as PNG"
        )
        
        if filepath:
            # 1. Gather all X and Y coordinates to find the extreme edges of the drawing
            xs = [pt[0] for stroke in self.strokes for pt in stroke]
            ys = [pt[1] for stroke in self.strokes for pt in stroke]
            min_x, max_x = min(xs), max(xs)
            min_y, max_y = min(ys), max(ys)
            
            # 2. Calculate final image size based on the edges, plus a 15px border padding
            width = (max_x - min_x) + 30
            height = (max_y - min_y) + 30
            
            # 3. Create a blank, transparent canvas in memory
            img = Image.new('RGBA', (width, height), (255, 255, 255, 0))
            draw = ImageDraw.Draw(img)
            
            # 4. Draw the strokes onto the image, shifting them so they fit in the new crop
            for stroke in self.strokes:
                scaled_stroke = [(x - min_x + 15, y - min_y + 15) for x, y in stroke]
                draw.line(scaled_stroke, fill="black", width=3, joint="curve")
                
            # 5. Save to disk
            img.save(filepath)
            messagebox.showinfo("Success", "Signature exported as a transparent PNG!")

    def trigger_abort(self):
        """ The Panic Button. Sets the abort flag to True, instantly breaking the drawing loop. """
        self.abort_drawing = True
        self.status_label.config(text="ABORTED by user!", fg="red")

    def trigger_drawing(self):
        """ 
        Starts the drawing process in a 'Thread'. 
        If we didn't use a thread, the time.sleep() commands in the drawing process 
        would freeze the entire GUI and the hotkey listener until it finished.
        """
        self.abort_drawing = False # Reset the kill switch
        threading.Thread(target=self.draw_signature).start()

    def draw_signature(self):
        """
        The Master Engine. Handles countdowns, mathematical curve smoothing, 
        scaling, and physically dragging the mouse across the screen.
        """
        if not self.strokes:
            self.status_label.config(text="No signature loaded!", fg="red")
            return

        # Fetch the current values from the UI sliders
        scale = self.scale_var.get() / 100.0
        pyautogui.PAUSE = self.speed_var.get()
        delay = self.countdown_var.get()
        use_legacy_mode = self.legacy_mode.get()

        # --- 1. COUNTDOWN LOOP ---
        for i in range(delay, 0, -1):
            if self.abort_drawing: return # Check if user hit panic button
            self.status_label.config(text=f"Drawing starts in {i}...", fg="orange")
            if delay > 0: self.root.bell() # Play OS chime
            time.sleep(1)

        if self.abort_drawing: return
        self.status_label.config(text="Drawing in progress... (Shift+Esc to abort)", fg="blue")
        if delay > 0: self.root.bell() 

        # --- 2. CURVE SMOOTHING ALGORITHM ---
        strokes_to_draw = self.strokes
        
        if use_legacy_mode:
            strokes_to_draw = []
            for stroke in self.strokes:
                if len(stroke) < 3: 
                    # If it's just a dot or a straight line, leave it alone
                    strokes_to_draw.append(stroke)
                    continue
                
                current_stroke = stroke
                
                # CHAIKIN'S ALGORITHM:
                # We mathematically slice off the sharp corners of the line.
                # Running it twice creates a dense, buttery-smooth curve out of rigid points.
                for _ in range(2): 
                    new_stroke = [current_stroke[0]]
                    for j in range(len(current_stroke) - 1):
                        p0 = current_stroke[j]
                        p1 = current_stroke[j + 1]
                        
                        # Calculate new points at 25% and 75% along the line between the original points
                        qx, qy = 0.75 * p0[0] + 0.25 * p1[0], 0.75 * p0[1] + 0.25 * p1[1]
                        rx, ry = 0.25 * p0[0] + 0.75 * p1[0], 0.25 * p0[1] + 0.75 * p1[1]
                        
                        new_stroke.extend([(qx, qy), (rx, ry)])
                    new_stroke.append(current_stroke[-1])
                    current_stroke = new_stroke
                    
                strokes_to_draw.append(current_stroke)

        # --- 3. MOUSE EXECUTION ---
        # Record where the user's physical mouse is right now
        start_x, start_y = pyautogui.position()
        
        # Grab the very first coordinate drawn on the canvas. 
        # This acts as our "0,0" anchor point so we know how far to move relative to it.
        anchor_x = strokes_to_draw[0][0][0]
        anchor_y = strokes_to_draw[0][0][1]

        for stroke in strokes_to_draw:
            if self.abort_drawing: break

            # Calculate where to move for the start of the current pen stroke
            first_pt = stroke[0]
            current_x = start_x + (first_pt[0] - anchor_x) * scale
            current_y = start_y + (first_pt[1] - anchor_y) * scale

            # Lift the pen, move to the starting point, press the pen down
            pyautogui.mouseUp()
            pyautogui.moveTo(current_x, current_y)
            pyautogui.mouseDown()

            # Iterate through the rest of the points in the stroke
            for x, y in stroke[1:]:
                if self.abort_drawing: break 
                
                # Calculate the exact destination point on the screen, applying the user's Scale multiplier
                target_x = start_x + (x - anchor_x) * scale
                target_y = start_y + (y - anchor_y) * scale
                
                # Drag the mouse to the target
                pyautogui.moveTo(target_x, target_y)
                
                # If legacy mode is on, force a microscopic 3-millisecond pause.
                # This ensures older application engines have time to recognize the point 
                # before we move again, creating a continuous line instead of skipping data.
                if use_legacy_mode:
                    time.sleep(0.003) 
                
            # Lift the pen at the end of the stroke
            pyautogui.mouseUp()

        if not self.abort_drawing:
            self.status_label.config(text="Signature complete!", fg="green")

    # ==========================================
    # CANVAS & DATA MANAGEMENT
    # ==========================================
    def refresh_listbox(self):
        """ Scans the 'signatures' folder and populates the left-hand UI list """
        self.listbox.delete(0, tk.END)
        for filename in os.listdir(self.save_dir):
            if filename.endswith(".json"):
                self.listbox.insert(tk.END, filename[:-5]) # [:-5] removes the '.json' text

    def start_stroke(self, event):
        """ Triggered the exact moment the mouse button clicks down on the canvas """
        self.current_stroke = [(event.x, event.y)]
        self.listbox.selection_clear(0, tk.END) # Deselect the UI list if they start a new drawing
        self.status_label.config(text="Drawing...", fg="black")

    def record_motion(self, event):
        """ Triggered continuously as the mouse is dragged across the canvas """
        self.current_stroke.append((event.x, event.y))
        
        # Draw a physical black line on the UI so the user can see what they are doing
        x1, y1 = self.current_stroke[-2]
        x2, y2 = self.current_stroke[-1]
        self.canvas.create_line(x1, y1, x2, y2, fill="black", width=2, smooth=True)

    def end_stroke(self, event):
        """ Triggered when the mouse button is released. Saves the stroke to the master list. """
        if self.current_stroke:
            self.strokes.append(self.current_stroke)
            self.current_stroke = []

    def clear_canvas(self):
        """ Deletes everything from the UI canvas and empties the master list. """
        self.canvas.delete("all")
        self.strokes = []
        self.listbox.selection_clear(0, tk.END)
        self.status_label.config(text="Canvas cleared.", fg="black")

    def save_signature(self):
        """ Prompts the user for a name, formats the coordinate data as JSON, and saves the file. """
        if not self.strokes:
            messagebox.showwarning("Warning", "The canvas is empty!")
            return
        
        sig_name = simpledialog.askstring("Save Signature", "Enter a name for this signature:")
        if sig_name:
            filepath = os.path.join(self.save_dir, f"{sig_name}.json")
            with open(filepath, 'w') as f:
                json.dump(self.strokes, f) # Convert lists to JSON text
                
            self.refresh_listbox() # Update the UI list to show the new file
            self.status_label.config(text=f"Saved '{sig_name}'.", fg="green")

    def load_selected_signature(self, event):
        """ Reads a saved JSON file and instantly redraws it on the canvas so the user can preview it. """
        selection = self.listbox.curselection()
        if not selection: return
            
        sig_name = self.listbox.get(selection[0])
        filepath = os.path.join(self.save_dir, f"{sig_name}.json")
        
        try:
            with open(filepath, 'r') as f:
                self.strokes = json.load(f) # Convert JSON text back into Python lists
            self.redraw_canvas()
            self.status_label.config(text=f"Loaded '{sig_name}'.", fg="green")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load signature.\n\nDetails: {e}")

    def redraw_canvas(self):
        """ A helper function to recreate visual black lines on the canvas based on loaded data. """
        self.canvas.delete("all")
        for stroke in self.strokes:
            for i in range(len(stroke) - 1):
                x1, y1 = stroke[i]
                x2, y2 = stroke[i+1]
                self.canvas.create_line(x1, y1, x2, y2, fill="black", width=2, smooth=True)

    def on_closing(self):
        """ Cleanup function. Ensures the global keyboard listener stops when you close the app. """
        self.listener.stop()
        self.root.destroy()

    def run(self):
        """ Standard Tkinter command to start the infinite loop that keeps the window open. """
        self.root.mainloop()

# ==========================================
# LAUNCH LOGIC
# ==========================================
if __name__ == "__main__":
    app = SignatureApp()
    app.run()