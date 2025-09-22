#!/usr/bin/env python3
"""
SpaceGuard - Safety Equipment Detection System
Real-time monitoring and detection of critical safety equipment

Professional desktop application for space station safety monitoring
Version 1.0 - Production Release
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
import numpy as np
from PIL import Image, ImageTk
import threading
import time
from ultralytics import YOLO
import os

class SpaceGuardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SpaceGuard - Safety Equipment Detection System")
        self.root.geometry("1400x900")
        self.root.configure(bg="#f0f0f0")
        
        # Safety equipment categories
        self.classes = {
            0: "Oxygen Tank",
            1: "Nitrogen Tank", 
            2: "First Aid Box",
            3: "Fire Alarm",
            4: "Safety Switch Panel",
            5: "Emergency Phone",
            6: "Fire Extinguisher"
        }
        
        # Status indicators
        self.status_colors = {
            "detected": "#28a745",     # Success green
            "missing": "#dc3545",      # Danger red  
            "warning": "#ffc107"       # Warning amber
        }
        
        # Initialize variables
        self.model = None
        self.current_image = None
        self.detection_running = False
        self.webcam_running = False
        self.cap = None
        self.detection_results = {}
        
        self.setup_ui()
        self.load_model()
        
    def setup_ui(self):
        """Create the professional user interface"""
        # Configure styles
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure custom styles
        style.configure('Title.TLabel', font=('Segoe UI', 16, 'bold'), foreground='#2c3e50')
        style.configure('Heading.TLabel', font=('Segoe UI', 12, 'bold'), foreground='#34495e')
        style.configure('Status.TLabel', font=('Segoe UI', 10), foreground='#7f8c8d')
        
        # Main container
        main_container = tk.Frame(self.root, bg="#f8f9fa")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header section
        header_frame = tk.Frame(main_container, bg="#ffffff", relief="solid", bd=1)
        header_frame.pack(fill="x", pady=(0, 20))
        
        # Title and info
        title_frame = tk.Frame(header_frame, bg="#ffffff")
        title_frame.pack(fill="x", padx=20, pady=15)
        
        title_label = tk.Label(
            title_frame, 
            text="SpaceGuard Safety Equipment Detection",
            font=("Segoe UI", 18, "bold"),
            fg="#2c3e50",
            bg="#ffffff"
        )
        title_label.pack(side="left")
        
        version_label = tk.Label(
            title_frame,
            text="Version 1.0",
            font=("Segoe UI", 10),
            fg="#7f8c8d", 
            bg="#ffffff"
        )
        version_label.pack(side="right")
        
        subtitle_label = tk.Label(
            header_frame,
            text="Real-time detection and monitoring of critical safety equipment",
            font=("Segoe UI", 11),
            fg="#6c757d",
            bg="#ffffff"
        )
        subtitle_label.pack(padx=20, pady=(0, 15))
        
        # Main content area
        content_frame = tk.Frame(main_container, bg="#f8f9fa")
        content_frame.pack(fill="both", expand=True)
        
        # Left panel - Controls and status
        left_panel = tk.Frame(content_frame, bg="#ffffff", relief="solid", bd=1, width=350)
        left_panel.pack(side="left", fill="y", padx=(0, 20))
        left_panel.pack_propagate(False)
        
        # Control panel
        control_frame = tk.LabelFrame(
            left_panel, 
            text="Control Panel", 
            font=("Segoe UI", 12, "bold"),
            fg="#495057",
            bg="#ffffff",
            relief="groove",
            bd=2
        )
        control_frame.pack(fill="x", padx=15, pady=15)
        
        # Control buttons with professional styling
        button_style = {
            "font": ("Segoe UI", 10, "bold"),
            "height": 2,
            "relief": "raised",
            "bd": 2,
            "cursor": "hand2"
        }
        
        self.load_image_btn = tk.Button(
            control_frame,
            text="Load Image File",
            command=self.load_image,
            bg="#007bff",
            fg="white",
            activebackground="#0056b3",
            **button_style
        )
        self.load_image_btn.pack(fill="x", padx=10, pady=8)
        
        self.webcam_btn = tk.Button(
            control_frame,
            text="Start Camera Feed",
            command=self.toggle_webcam,
            bg="#28a745", 
            fg="white",
            activebackground="#1e7e34",
            **button_style
        )
        self.webcam_btn.pack(fill="x", padx=10, pady=8)
        
        self.detect_btn = tk.Button(
            control_frame,
            text="Run Detection Analysis",
            command=self.run_detection,
            bg="#fd7e14",
            fg="white",
            activebackground="#e55100",
            **button_style
        )
        self.detect_btn.pack(fill="x", padx=10, pady=8)
        
        # Add test button for easy demo
        self.test_btn = tk.Button(
            control_frame,
            text="Load Sample Image",
            command=self.test_with_sample_image,
            bg="#6f42c1",
            fg="white",
            activebackground="#5a2d91",
            **button_style
        )
        self.test_btn.pack(fill="x", padx=10, pady=8)
        
        # Safety status panel
        status_frame = tk.LabelFrame(
            left_panel,
            text="Equipment Status Monitor",
            font=("Segoe UI", 12, "bold"),
            fg="#495057",
            bg="#ffffff",
            relief="groove",
            bd=2
        )
        status_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Status header
        status_header = tk.Frame(status_frame, bg="#ffffff")
        status_header.pack(fill="x", padx=10, pady=10)
        
        tk.Label(
            status_header,
            text="Equipment Type",
            font=("Segoe UI", 10, "bold"),
            fg="#495057",
            bg="#ffffff",
            anchor="w"
        ).pack(side="left")
        
        tk.Label(
            status_header,
            text="Status",
            font=("Segoe UI", 10, "bold"),
            fg="#495057",
            bg="#ffffff",
            anchor="e"
        ).pack(side="right")
        
        # Separator line
        separator = tk.Frame(status_frame, height=1, bg="#dee2e6")
        separator.pack(fill="x", padx=10, pady=(0, 10))
        
        # Create status indicators for each safety object
        self.status_labels = {}
        for class_id, class_name in self.classes.items():
            item_frame = tk.Frame(status_frame, bg="#ffffff")
            item_frame.pack(fill="x", padx=10, pady=3)
            
            # Equipment name
            name_label = tk.Label(
                item_frame,
                text=class_name,
                font=("Segoe UI", 10),
                fg="#495057",
                bg="#ffffff",
                anchor="w"
            )
            name_label.pack(side="left")
            
            # Status container
            status_container = tk.Frame(item_frame, bg="#ffffff")
            status_container.pack(side="right")
            
            # Status indicator
            status_indicator = tk.Label(
                status_container,
                text="Not Detected",
                font=("Segoe UI", 9),
                fg="#6c757d",
                bg="#ffffff"
            )
            status_indicator.pack(side="right")
            
            # Count display
            count_label = tk.Label(
                status_container,
                text="",
                font=("Segoe UI", 9, "bold"),
                fg="#495057",
                bg="#ffffff"
            )
            count_label.pack(side="right", padx=(0, 10))
            
            self.status_labels[class_id] = {
                'indicator': status_indicator,
                'count': count_label,
                'detected_count': 0
            }
        
        # Right panel - Image display
        right_panel = tk.Frame(content_frame, bg="#ffffff", relief="solid", bd=1)
        right_panel.pack(side="right", fill="both", expand=True)
        
        # Image display header
        display_header = tk.Frame(right_panel, bg="#f8f9fa", height=50)
        display_header.pack(fill="x")
        display_header.pack_propagate(False)
        
        display_title = tk.Label(
            display_header,
            text="Detection Display",
            font=("Segoe UI", 14, "bold"),
            fg="#495057",
            bg="#f8f9fa"
        )
        display_title.pack(side="left", padx=20, pady=15)
        
        # Display info
        self.display_info = tk.Label(
            display_header,
            text="No image loaded",
            font=("Segoe UI", 10),
            fg="#6c757d",
            bg="#f8f9fa"
        )
        self.display_info.pack(side="right", padx=20, pady=15)
        
        # Image display area
        image_container = tk.Frame(right_panel, bg="#ffffff")
        image_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.image_label = tk.Label(
            image_container,
            text="Load an image or start camera feed to begin detection analysis",
            font=("Segoe UI", 12),
            fg="#6c757d",
            bg="#f8f9fa",
            relief="solid",
            bd=1,
            width=60,
            height=20
        )
        self.image_label.pack(expand=True, fill="both", padx=10, pady=10)
        
        # Status bar
        self.status_bar = tk.Label(
            self.root,
            text="Ready - Load an image or start camera to begin detection",
            font=("Segoe UI", 10),
            fg="#495057",
            bg="#e9ecef",
            anchor="w",
            relief="sunken",
            bd=1
        )
        self.status_bar.pack(fill="x", side="bottom")
        
    def load_model(self):
        """Load the YOLOv11 detection model"""
        try:
            self.update_status("Loading detection model...")
            
            # Try to load trained model first, fallback to pretrained
            model_paths = [
                "epoch50.pt",  # Our verified model (55.7% mAP@0.5)
                "best.pt",  # Trained model
                "../epoch50.pt",  # Model in parent directory
                "../ptfiles/best (2).pt",  # Model in ptfiles
                "../ptfiles/last.pt",  # Last training checkpoint
                "runs/detect/train/weights/best.pt",  # Local training result
                "runs/detect/train*/weights/best.pt",  # Any training run
                "yolov11n.pt"  # Fallback to nano for demo
            ]
            
            model_loaded = False
            for path in model_paths:
                try:
                    if os.path.exists(path):
                        self.model = YOLO(path)
                        model_loaded = True
                        self.update_status(f"Model loaded successfully: {path}")
                        break
                    # Handle glob patterns for runs directory
                    elif "*" in path:
                        import glob
                        matching_files = glob.glob(path)
                        if matching_files:
                            self.model = YOLO(matching_files[0])
                            model_loaded = True
                            self.update_status(f"Model loaded successfully: {matching_files[0]}")
                            break
                except Exception as e:
                    continue  # Try next path
            
            if not model_loaded:
                # Download YOLOv11n as fallback
                self.update_status("Downloading YOLOv11n model for demonstration...")
                self.model = YOLO("yolov11n.pt")
                self.update_status("Using YOLOv11n demo model - Upload your trained model for full functionality")
                
        except Exception as e:
            self.update_status(f"Error loading model: {str(e)}")
            messagebox.showerror("Model Loading Error", f"Could not load detection model:\n{str(e)}\n\nTrying to continue with demo model...")
            try:
                self.model = YOLO("yolov11n.pt")
                self.update_status("Fallback to demo model successful")
            except:
                self.model = None
                self.update_status("Failed to load any model")
    
    def load_image(self):
        """Load image from file"""
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                # Load and display image
                image = cv2.imread(file_path)
                if image is not None:
                    self.current_image = image
                    self.display_image(image)
                    self.display_info.config(text=f"Image: {os.path.basename(file_path)}")
                    self.update_status(f"Image loaded: {os.path.basename(file_path)}")
                else:
                    raise ValueError("Could not read image file")
                    
            except Exception as e:
                messagebox.showerror("Load Error", f"Could not load image:\n{str(e)}")
                self.update_status("Failed to load image")
    
    def toggle_webcam(self):
        """Start/stop webcam feed"""
        if not self.webcam_running:
            try:
                self.cap = cv2.VideoCapture(0)
                if self.cap.isOpened():
                    self.webcam_running = True
                    self.webcam_btn.config(text="Stop Camera Feed", bg="#dc3545", activebackground="#c82333")
                    self.display_info.config(text="Camera feed active")
                    self.update_status("Camera started successfully")
                    self.webcam_thread = threading.Thread(target=self.webcam_loop, daemon=True)
                    self.webcam_thread.start()
                else:
                    raise Exception("Could not open webcam")
                    
            except Exception as e:
                messagebox.showerror("Webcam Error", f"Could not start webcam:\n{str(e)}")
                self.update_status("❌ Webcam failed to start")
        else:
            self.webcam_running = False
            if self.cap:
                self.cap.release()
            self.webcam_btn.config(text="Start Camera Feed", bg="#28a745", activebackground="#1e7e34")
            self.display_info.config(text="Camera stopped")
            self.update_status("Camera feed stopped")
    
    def webcam_loop(self):
        """Webcam capture loop"""
        while self.webcam_running:
            ret, frame = self.cap.read()
            if ret:
                self.current_image = frame
                self.display_image(frame)
                
                # Auto-detect if enabled
                if self.detection_running:
                    self.detect_objects(frame)
                    
                time.sleep(0.033)  # ~30 FPS
            else:
                break
    
    def run_detection(self):
        """Run object detection on current image"""
        if self.current_image is None:
            messagebox.showwarning("No Image", "Please load an image or start camera feed first")
            return
            
        if self.model is None:
            messagebox.showerror("No Model", "Detection model is not loaded. Please check the application setup.")
            return
        
        # Toggle detection for webcam
        if self.webcam_running:
            self.detection_running = not self.detection_running
            if self.detection_running:
                self.detect_btn.config(text="Pause Detection", bg="#6c757d", activebackground="#545b62")
                self.update_status("Real-time detection enabled")
            else:
                self.detect_btn.config(text="Run Detection Analysis", bg="#fd7e14", activebackground="#e55100")
                self.update_status("Detection paused")
        else:
            # Single image detection
            self.detect_objects(self.current_image)
    
    def detect_objects(self, image):
        """Perform object detection on image"""
        try:
            if self.model is None:
                self.update_status("No model available for detection")
                return
                
            # Run YOLO detection
            results = self.model(image, verbose=False)
            
            # Reset detection counts
            for class_id in self.classes.keys():
                self.status_labels[class_id]['detected_count'] = 0
            
            # Process detections
            annotated_image = image.copy()
            
            if len(results) > 0 and len(results[0].boxes) > 0:
                boxes = results[0].boxes
                
                for box in boxes:
                    # Get detection info
                    conf = float(box.conf[0])
                    cls = int(box.cls[0])
                    
                    # Filter by confidence (>50%)
                    if conf > 0.5:
                        # Get coordinates
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        
                        # Count detection
                        if cls in self.classes:
                            self.status_labels[cls]['detected_count'] += 1
                        
                        # Draw bounding box
                        color = (0, 255, 0)  # Green
                        cv2.rectangle(annotated_image, (x1, y1), (x2, y2), color, 2)
                        
                        # Draw label
                        if cls in self.classes:
                            label = f"{self.classes[cls]}: {conf:.2f}"
                            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
                            cv2.rectangle(annotated_image, (x1, y1-label_size[1]-10), 
                                        (x1+label_size[0], y1), color, -1)
                            cv2.putText(annotated_image, label, (x1, y1-5), 
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
            
            # Update status indicators
            self.update_safety_status()
            
            # Display annotated image
            self.display_image(annotated_image)
            
            if not self.webcam_running:
                total_detected = sum(self.status_labels[cls]['detected_count'] for cls in self.classes.keys())
                self.update_status(f"Detection analysis complete - {total_detected} safety objects detected")
                
        except Exception as e:
            error_msg = f"Detection error: {str(e)}"
            self.update_status(error_msg)
            print(f"Detection error details: {e}")  # For debugging
            # Continue with original image if detection fails
            self.display_image(image)
    
    def update_safety_status(self):
        """Update safety equipment status indicators"""
        for class_id, info in self.status_labels.items():
            count = info['detected_count']
            indicator = info['indicator']
            count_label = info['count']
            
            if count > 0:
                # Equipment detected
                indicator.config(text="Detected", fg=self.status_colors["detected"])
                count_label.config(text=f"({count})", fg=self.status_colors["detected"])
            else:
                # Equipment not detected
                indicator.config(text="Not Detected", fg=self.status_colors["missing"])
                count_label.config(text="", fg=self.status_colors["missing"])
    
    def display_image(self, cv_image):
        """Display OpenCV image in tkinter label"""
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
        
        # Resize to fit display
        height, width = rgb_image.shape[:2]
        max_width, max_height = 800, 600
        
        scale = min(max_width/width, max_height/height)
        new_width = int(width * scale)
        new_height = int(height * scale)
        
        resized_image = cv2.resize(rgb_image, (new_width, new_height))
        
        # Convert to PIL and display
        pil_image = Image.fromarray(resized_image)
        photo = ImageTk.PhotoImage(pil_image)
        
        self.image_label.config(image=photo, text="", bg="#ffffff")
        self.image_label.image = photo  # Keep reference
    
    def test_with_sample_image(self):
        """Test the application with a sample image from the dataset"""
        try:
            # Try to load a sample image from hub_dataset
            sample_paths = [
                "hub_dataset/test/images",
                "hub_dataset/train/images", 
                "hub_dataset/val/images"
            ]
            
            for path in sample_paths:
                if os.path.exists(path):
                    images = [f for f in os.listdir(path) if f.endswith(('.png', '.jpg', '.jpeg'))]
                    if images:
                        sample_image = os.path.join(path, images[0])
                        image = cv2.imread(sample_image)
                        if image is not None:
                            self.current_image = image
                            self.display_image(image)
                            self.display_info.config(text=f"Sample: {images[0]}")
                            self.update_status(f"Loaded sample image: {images[0]}")
                            return True
            
            self.update_status("No sample images found in dataset")
            return False
            
        except Exception as e:
            self.update_status(f"Error loading sample image: {e}")
            return False
    
    def update_status(self, message):
        """Update status bar with timestamp"""
        import time
        timestamp = time.strftime("%H:%M:%S")
        self.status_bar.config(text=f"[{timestamp}] {message}")
        self.root.update()

def main():
    """Run the SpaceGuard safety equipment detection application"""
    root = tk.Tk()
    
    # Set application icon (if available)
    try:
        # You can add an icon file here if desired
        # root.iconbitmap('icon.ico')  # Windows
        # root.iconphoto(False, tk.PhotoImage(file='icon.png'))  # Cross-platform
        pass
    except:
        pass
    
    app = SpaceGuardApp(root)
    
    # Handle window closing properly
    def on_closing():
        if hasattr(app, 'webcam_running') and app.webcam_running:
            app.webcam_running = False
            if hasattr(app, 'cap') and app.cap:
                app.cap.release()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    # Center the window on screen
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()

if __name__ == "__main__":
    main()