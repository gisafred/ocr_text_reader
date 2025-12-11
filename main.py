import sys
import os

# Check if running in conda environment
try:
    import pytesseract
    import cv2
    import tkinter as tk
    from PIL import Image, ImageTk
    print("✓ All required packages are available")
except ImportError as e:
    print(f"✗ Missing package: {e}")
    print("\nPlease install missing packages using:")
    print("  conda install -c conda-forge opencv pillow")
    print("  pip install pytesseract")
    sys.exit(1)

# Check Tesseract installation
try:
    pytesseract.get_tesseract_version()
    print("✓ Tesseract is properly installed")
except Exception as e:
    print(f"✗ Tesseract error: {e}")
    print("\nPlease install Tesseract:")
    print("  Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki")
    print("  Mac/Linux: conda install -c conda-forge tesseract")
    sys.exit(1)

# Now import the rest
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw
import pytesseract
import cv2
import numpy as np
from datetime import datetime
import threading
import os

class TextScannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Printed Text Scanner - Conda")
        self.root.geometry("1200x800")
        
        # Center window
        self.center_window()
        
        # Variables
        self.image = None
        self.original_image = None
        self.camera_active = False
        self.cap = None
        self.roi = None
        self.roi_start = None
        self.roi_end = None
        self.drawing_roi = False
        self.extracted_text = ""
        
        # Configure styles
        self.setup_styles()
        
        # Setup GUI
        self.setup_gui()
        
        # Bind close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Status bar
        self.setup_status_bar()
    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_styles(self):
        """Configure ttk styles"""
        style = ttk.Style()
        
        # Configure colors based on theme
        self.bg_color = "#f0f0f0"
        self.fg_color = "#333333"
        self.accent_color = "#007acc"
        
        style.theme_use('clam')
        
        style.configure('Title.TLabel', 
                       font=('Segoe UI', 16, 'bold'),
                       foreground=self.accent_color)
        
        style.configure('Header.TLabel', 
                       font=('Segoe UI', 11, 'bold'))
        
        style.configure('Action.TButton',
                       font=('Segoe UI', 10, 'bold'),
                       padding=8)
        
        style.map('Action.TButton',
                 foreground=[('active', 'white'), ('pressed', 'white')],
                 background=[('active', '#005a9e'), ('pressed', '#004a7f')])
    
    def setup_status_bar(self):
        """Create status bar at bottom"""
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        
        status_bar = ttk.Label(self.root, 
                              textvariable=self.status_var,
                              relief=tk.SUNKEN, 
                              anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def update_status(self, message):
        """Update status bar message"""
        self.status_var.set(message)
        self.root.update_idletasks()
    
    def setup_gui(self):
        # Main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Title
        title_label = ttk.Label(main_container, 
                               text="📄 Printed Text Scanner",
                               style='Title.TLabel')
        title_label.pack(pady=(0, 15))
        
        # Content frame
        content_frame = ttk.Frame(main_container)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left panel - Image display
        left_panel = ttk.LabelFrame(content_frame, text="Image Preview", padding=10)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.setup_image_display(left_panel)
        
        # Right panel - Controls and text display
        right_panel = ttk.Frame(content_frame, width=450)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH)
        
        # Controls section
        controls_panel = ttk.LabelFrame(right_panel, text="Controls", padding=10)
        controls_panel.pack(fill=tk.X, pady=(0, 10))
        self.setup_controls(controls_panel)
        
        # Text display section
        text_panel = ttk.LabelFrame(right_panel, text="Extracted Text", padding=10)
        text_panel.pack(fill=tk.BOTH, expand=True)
        self.setup_text_display(text_panel)
    
    def setup_image_display(self, parent):
        """Setup image display canvas"""
        # Canvas frame with border
        canvas_frame = ttk.Frame(parent, relief=tk.SUNKEN, borderwidth=2)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        # Canvas for image display
        self.canvas = tk.Canvas(canvas_frame, bg='#2d2d2d', cursor="cross")
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        # Bind mouse events for ROI selection
        self.canvas.bind("<ButtonPress-1>", self.start_roi)
        self.canvas.bind("<B1-Motion>", self.draw_roi)
        self.canvas.bind("<ButtonRelease-1>", self.end_roi)
        
        # Image reference
        self.tk_image = None
        
        # Info label
        self.image_info = ttk.Label(parent, text="No image loaded")
        self.image_info.pack(pady=(5, 0))
    
    def setup_controls(self, parent):
        """Setup control buttons and options"""
        # File operations
        file_frame = ttk.LabelFrame(parent, text="File Operations", padding=10)
        file_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(file_frame, text="📁 Load Image", 
                  command=self.load_image, 
                  style='Action.TButton').pack(fill=tk.X, pady=2)
        
        ttk.Button(file_frame, text="💾 Save Image", 
                  command=self.save_image).pack(fill=tk.X, pady=2)
        
        # Camera operations
        camera_frame = ttk.LabelFrame(parent, text="Camera", padding=10)
        camera_frame.pack(fill=tk.X, pady=(0, 10))
        
        camera_btn_frame = ttk.Frame(camera_frame)
        camera_btn_frame.pack(fill=tk.X)
        
        self.camera_btn = ttk.Button(camera_btn_frame, text="📷 Start Camera", 
                                    command=self.toggle_camera)
        self.camera_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        ttk.Button(camera_btn_frame, text="📸 Capture", 
                  command=self.capture_from_camera,
                  state='disabled').pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        # OCR Settings
        ocr_frame = ttk.LabelFrame(parent, text="OCR Settings", padding=10)
        ocr_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Language selection
        lang_frame = ttk.Frame(ocr_frame)
        lang_frame.pack(fill=tk.X, pady=5)
        ttk.Label(lang_frame, text="Language:").pack(side=tk.LEFT)
        self.lang_var = tk.StringVar(value='eng')
        lang_combo = ttk.Combobox(lang_frame, textvariable=self.lang_var,
                                 values=['eng', 'spa', 'fra', 'deu', 'jpn', 'chi_sim'],
                                 state='readonly', width=15)
        lang_combo.pack(side=tk.RIGHT)
        
        # ROI controls
        roi_frame = ttk.Frame(ocr_frame)
        roi_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(roi_frame, text="⬜ Select ROI", 
                  command=self.enable_roi_selection).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        ttk.Button(roi_frame, text="❌ Clear ROI", 
                  command=self.clear_roi).pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        # Overlay toggle
        self.overlay_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(ocr_frame, text="Show Text Detection Boxes", 
                       variable=self.overlay_var).pack(anchor=tk.W, pady=5)
        
        # Run OCR button
        ttk.Button(parent, text="🔍 RUN OCR", 
                  command=self.run_ocr, 
                  style='Action.TButton').pack(fill=tk.X, pady=10)
        
        # Save text button
        ttk.Button(parent, text="💾 Save Text", 
                  command=self.save_text).pack(fill=tk.X, pady=2)
    
    def setup_text_display(self, parent):
        """Setup text display area"""
        # Text display with scrollbar
        text_container = ttk.Frame(parent)
        text_container.pack(fill=tk.BOTH, expand=True)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(text_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Text widget
        self.text_display = tk.Text(text_container, 
                                   wrap=tk.WORD,
                                   yscrollcommand=scrollbar.set,
                                   font=('Consolas', 10),
                                   height=20,
                                   bg='#fafafa',
                                   relief=tk.SUNKEN,
                                   borderwidth=2)
        self.text_display.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar.config(command=self.text_display.yview)
        
        # Text stats
        stats_frame = ttk.Frame(parent)
        stats_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.stats_label = ttk.Label(stats_frame, 
                                    text="Characters: 0 | Words: 0 | Lines: 0",
                                    font=('Segoe UI', 9))
        self.stats_label.pack(anchor=tk.W)
    
    def load_image(self):
        """Load image from file"""
        if self.camera_active:
            self.toggle_camera()
        
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.gif"),
                ("JPEG files", "*.jpg *.jpeg"),
                ("PNG files", "*.png"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                self.update_status("Loading image...")
                self.image = Image.open(file_path)
                self.original_image = self.image.copy()
                self.display_image()
                self.clear_roi()
                
                # Update image info
                info_text = f"{self.image.size[0]} × {self.image.size[1]} pixels | {os.path.basename(file_path)}"
                self.image_info.config(text=info_text)
                self.update_status(f"Loaded: {os.path.basename(file_path)}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image:\n{str(e)}")
                self.update_status("Error loading image")
    
    def display_image(self):
        """Display image on canvas"""
        if self.image:
            # Resize image to fit canvas
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            
            if canvas_width > 1 and canvas_height > 1:
                img_ratio = self.image.width / self.image.height
                canvas_ratio = canvas_width / canvas_height
                
                if img_ratio > canvas_ratio:
                    new_width = canvas_width
                    new_height = int(canvas_width / img_ratio)
                else:
                    new_height = canvas_height
                    new_width = int(canvas_height * img_ratio)
                
                display_img = self.image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                self.tk_image = ImageTk.PhotoImage(display_img)
                
                self.canvas.delete("all")
                self.canvas.create_image(canvas_width//2, canvas_height//2, 
                                       anchor=tk.CENTER, image=self.tk_image)
                
                # Draw ROI if exists
                if self.roi:
                    self.draw_roi_rectangle()
    
    def toggle_camera(self):
        """Toggle camera on/off"""
        if not self.camera_active:
            try:
                self.cap = cv2.VideoCapture(0)
                if not self.cap.isOpened():
                    messagebox.showerror("Error", "Cannot open camera")
                    return
                
                self.camera_active = True
                self.camera_btn.config(text="⏹️ Stop Camera")
                self.update_status("Camera started")
                self.update_camera_feed()
            except Exception as e:
                messagebox.showerror("Error", f"Cannot access camera:\n{str(e)}")
        else:
            self.camera_active = False
            self.camera_btn.config(text="📷 Start Camera")
            if self.cap:
                self.cap.release()
                self.cap = None
            self.update_status("Camera stopped")
    
    def update_camera_feed(self):
        """Update camera feed"""
        if self.camera_active and self.cap:
            ret, frame = self.cap.read()
            if ret:
                # Convert BGR to RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                self.image = Image.fromarray(frame_rgb)
                self.display_image()
            
            # Schedule next update
            if self.camera_active:
                self.root.after(30, self.update_camera_feed)
    
    def capture_from_camera(self):
        """Capture image from camera"""
        if self.camera_active and self.cap:
            ret, frame = self.cap.read()
            if ret:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                self.image = Image.fromarray(frame_rgb)
                self.original_image = self.image.copy()
                self.toggle_camera()  # Stop camera after capture
                self.display_image()
                self.update_status("Image captured from camera")
    
    def enable_roi_selection(self):
        """Enable ROI selection mode"""
        self.drawing_roi = True
        self.canvas.config(cursor="cross")
        self.update_status("Click and drag to select region of interest")
    
    def start_roi(self, event):
        """Start drawing ROI"""
        if self.drawing_roi and self.image:
            self.roi_start = (event.x, event.y)
            self.canvas.delete("roi_temp")
    
    def draw_roi(self, event):
        """Draw temporary ROI rectangle"""
        if self.roi_start and self.drawing_roi:
            self.canvas.delete("roi_temp")
            self.roi_end = (event.x, event.y)
            self.canvas.create_rectangle(self.roi_start[0], self.roi_start[1],
                                        self.roi_end[0], self.roi_end[1],
                                        outline="red", width=2, 
                                        dash=(5, 5), tags="roi_temp")
    
    def end_roi(self, event):
        """Finalize ROI selection"""
        if self.roi_start and self.drawing_roi:
            self.roi_end = (event.x, event.y)
            
            # Ensure coordinates are in correct order
            x1, y1 = self.roi_start
            x2, y2 = self.roi_end
            self.roi = (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
            
            self.drawing_roi = False
            self.canvas.config(cursor="")
            self.draw_roi_rectangle()
            self.update_status(f"ROI selected: {self.roi}")
    
    def draw_roi_rectangle(self):
        """Draw permanent ROI rectangle"""
        if self.roi:
            self.canvas.delete("roi")
            self.canvas.create_rectangle(self.roi[0], self.roi[1],
                                        self.roi[2], self.roi[3],
                                        outline="cyan", width=2, tags="roi")
    
    def clear_roi(self):
        """Clear ROI selection"""
        self.roi = None
        self.roi_start = None
        self.roi_end = None
        self.canvas.delete("roi")
        self.canvas.delete("roi_temp")
        self.update_status("ROI cleared")
    
    def run_ocr(self):
        """Run OCR on image"""
        if not self.image:
            messagebox.showwarning("Warning", "Please load an image first")
            return
        
        try:
            self.update_status("Running OCR...")
            
            # Get OCR language
            lang = self.lang_var.get()
            
            # Convert PIL Image for OCR
            if self.roi:
                # Get image coordinates (convert from canvas coordinates)
                img_width, img_height = self.image.size
                canvas_width = self.canvas.winfo_width()
                canvas_height = self.canvas.winfo_height()
                
                if canvas_width > 1 and canvas_height > 1:
                    # Calculate scaling factors
                    scale_x = img_width / canvas_width
                    scale_y = img_height / canvas_height
                    
                    # Convert ROI coordinates
                    roi_img = (
                        int(self.roi[0] * scale_x),
                        int(self.roi[1] * scale_y),
                        int(self.roi[2] * scale_x),
                        int(self.roi[3] * scale_y)
                    )
                    
                    # Ensure ROI is within bounds
                    roi_img = (
                        max(0, min(roi_img[0], img_width)),
                        max(0, min(roi_img[1], img_height)),
                        max(0, min(roi_img[2], img_width)),
                        max(0, min(roi_img[3], img_height))
                    )
                    
                    # Crop image (ensure valid crop)
                    if roi_img[2] > roi_img[0] and roi_img[3] > roi_img[1]:
                        ocr_image = self.image.crop(roi_img)
                    else:
                        ocr_image = self.image.copy()
                else:
                    ocr_image = self.image.copy()
            else:
                ocr_image = self.image.copy()
            
            # Preprocess image for better OCR
            ocr_image = self.preprocess_image(ocr_image)
            
            # Perform OCR in a separate thread to prevent GUI freeze
            def ocr_thread():
                try:
                    self.extracted_text = pytesseract.image_to_string(ocr_image, lang=lang)
                    
                    # Update GUI in main thread
                    self.root.after(0, self.update_text_display)
                    
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("OCR Error", str(e)))
                    self.root.after(0, lambda: self.update_status("OCR failed"))
            
            # Start OCR thread
            threading.Thread(target=ocr_thread, daemon=True).start()
            
        except Exception as e:
            messagebox.showerror("Error", f"OCR failed:\n{str(e)}")
            self.update_status("Error during OCR")
    
    def preprocess_image(self, image):
        """Preprocess image for better OCR results"""
        # Convert to grayscale
        if image.mode != 'L':
            image = image.convert('L')
        
        # Convert to numpy array for OpenCV processing
        img_array = np.array(image)
        
        # Apply thresholding
        _, img_array = cv2.threshold(img_array, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Denoising
        img_array = cv2.medianBlur(img_array, 3)
        
        # Convert back to PIL Image
        return Image.fromarray(img_array)
    
    def update_text_display(self):
        """Update text display with OCR results"""
        # Display text
        self.text_display.delete(1.0, tk.END)
        self.text_display.insert(1.0, self.extracted_text)
        
        # Update stats
        chars = len(self.extracted_text)
        words = len(self.extracted_text.split())
        lines = len(self.extracted_text.split('\n'))
        self.stats_label.config(text=f"Characters: {chars} | Words: {words} | Lines: {lines}")
        
        # Show overlay if enabled
        if self.overlay_var.get():
            self.show_text_overlay()
        
        self.update_status("OCR completed successfully!")
        messagebox.showinfo("Success", "Text extraction completed!")
    
    def show_text_overlay(self):
        """Show text detection overlay"""
        if not self.image:
            return
        
        try:
            # Get OCR data with bounding boxes
            lang = self.lang_var.get()
            ocr_image = self.image.copy()
            
            # Convert to grayscale for OCR data
            gray_image = ocr_image.convert('L')
            ocr_data = pytesseract.image_to_data(gray_image, lang=lang, output_type=pytesseract.Output.DICT)
            
            # Create overlay image
            overlay_image = ocr_image.convert('RGB')
            draw = ImageDraw.Draw(overlay_image)
            
            # Draw bounding boxes for detected text
            n_boxes = len(ocr_data['level'])
            for i in range(n_boxes):
                if int(ocr_data['conf'][i]) > 60:  # Confidence threshold
                    (x, y, w, h) = (ocr_data['left'][i], ocr_data['top'][i], 
                                   ocr_data['width'][i], ocr_data['height'][i])
                    draw.rectangle([x, y, x + w, y + h], outline='green', width=2)
            
            # Update display
            self.image = overlay_image
            self.display_image()
            
        except Exception as e:
            print(f"Overlay error: {e}")
    
    def save_text(self):
        """Save extracted text to file"""
        if not self.extracted_text:
            messagebox.showwarning("Warning", "No text to save. Please run OCR first.")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[
                ("Text files", "*.txt"),
                ("Markdown files", "*.md"),
                ("All files", "*.*")
            ],
            title="Save Extracted Text"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.extracted_text)
                
                self.update_status(f"Text saved to {os.path.basename(file_path)}")
                messagebox.showinfo("Success", f"Text saved to:\n{file_path}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save text:\n{str(e)}")
                self.update_status("Error saving text")
    
    def save_image(self):
        """Save current image to file"""
        if not self.image:
            messagebox.showwarning("Warning", "No image to save")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg"),
                ("BMP files", "*.bmp"),
                ("All files", "*.*")
            ],
            title="Save Image"
        )
        
        if file_path:
            try:
                self.image.save(file_path)
                self.update_status(f"Image saved to {os.path.basename(file_path)}")
                messagebox.showinfo("Success", f"Image saved to:\n{file_path}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save image:\n{str(e)}")
                self.update_status("Error saving image")
    
    def on_closing(self):
        """Handle window closing"""
        if self.camera_active and self.cap:
            self.cap.release()
        self.root.destroy()
    
    def on_resize(self, event):
        """Handle window resize"""
        if self.image:
            self.display_image()

def main():
    """Main function to run the application"""
    # Check Tesseract path
    try:
        # For Windows, you might need to set the path
        if os.name == 'nt':  # Windows
            # Common Tesseract installation paths
            possible_paths = [
                r'C:\Program Files\Tesseract-OCR\tesseract.exe',
                r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
                os.path.join(os.environ.get('ProgramFiles', ''), 'Tesseract-OCR', 'tesseract.exe')
            ]
            
            for path in possible_paths:
                if os.path.exists(path):
                    pytesseract.pytesseract.tesseract_cmd = path
                    break
            else:
                print("⚠ Tesseract not found in default locations.")
                print("Please install Tesseract or set the path manually.")
                print("Download from: https://github.com/UB-Mannheim/tesseract/wiki")
    except:
        pass
    
    # Create and run application
    root = tk.Tk()
    app = TextScannerApp(root)
    
    # Bind resize event
    root.bind('<Configure>', app.on_resize)
    
    # Run main loop
    root.mainloop()

if __name__ == "__main__":
    main()