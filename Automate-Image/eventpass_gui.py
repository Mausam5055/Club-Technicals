import tkinter as tk
from tkinter import filedialog, colorchooser, ttk, messagebox
import pandas as pd
import os
from PIL import Image, ImageDraw, ImageFont, ImageTk
import csv
import shutil
import sys

class EventPassGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Event Pass Generator")
        self.root.geometry("1000x650")
        
        self.csv_file_path = ""
        self.image_file_path = ""
        self.font_file_path = ""
        self.output_folder = ""
        self.names_column = ""
        self.text_color = (0, 0, 0)  # Default black
        self.font_size = 40
        self.text_x_position = 0
        self.text_y_position = 0
        self.preview_image = None
        self.template_image = None
        self.text_fields = []  # List of dicts: each for a text field (column, x, y, font size, color)
        self.text_field_frames = []
        self.font_styles = ["Regular", "Bold", "Italic", "Bold Italic"]  # Font style options
        self.text_alignments = ["Left", "Center", "Right"]  # Text alignment options
        
        # Create frames
        self.create_frames()
        
        # Create input file section
        self.create_input_section()
        
        # Create text fields section
        self.create_text_fields_section()
        
        # Create preview section
        self.create_preview_section()
        
        # Create action buttons
        self.create_action_buttons()
    
    def create_frames(self):
        # Left panel for inputs
        self.left_frame = ttk.LabelFrame(self.root, text="Settings")
        self.left_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        # Right panel for preview
        self.right_frame = ttk.LabelFrame(self.root, text="Preview")
        self.right_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        
        # Configure grid weights
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
    
    def create_input_section(self):
        # CSV Input
        ttk.Label(self.left_frame, text="CSV File:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.csv_path_entry = ttk.Entry(self.left_frame, width=30)
        self.csv_path_entry.grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(self.left_frame, text="Browse", command=self.browse_csv).grid(row=0, column=2, padx=5, pady=5)
        
        # CSV Column Selection (for filename)
        ttk.Label(self.left_frame, text="Filename Column:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.column_combobox = ttk.Combobox(self.left_frame, width=27)
        self.column_combobox.grid(row=1, column=1, padx=5, pady=5)
        
        # Image Template Input
        ttk.Label(self.left_frame, text="Template Image:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.image_path_entry = ttk.Entry(self.left_frame, width=30)
        self.image_path_entry.grid(row=2, column=1, padx=5, pady=5)
        ttk.Button(self.left_frame, text="Browse", command=self.browse_image).grid(row=2, column=2, padx=5, pady=5)
        
        # Font Input
        ttk.Label(self.left_frame, text="Font File:").grid(row=3, column=0, sticky="w", padx=5, pady=5)
        self.font_path_entry = ttk.Entry(self.left_frame, width=30)
        self.font_path_entry.grid(row=3, column=1, padx=5, pady=5)
        ttk.Button(self.left_frame, text="Browse", command=self.browse_font).grid(row=3, column=2, padx=5, pady=5)
        
        # Output Folder
        ttk.Label(self.left_frame, text="Output Folder:").grid(row=4, column=0, sticky="w", padx=5, pady=5)
        self.output_path_entry = ttk.Entry(self.left_frame, width=30)
        self.output_path_entry.grid(row=4, column=1, padx=5, pady=5)
        ttk.Button(self.left_frame, text="Browse", command=self.browse_output).grid(row=4, column=2, padx=5, pady=5)
    
    def create_text_fields_section(self):
        # Section for multiple text fields
        self.text_fields_frame = ttk.LabelFrame(self.left_frame, text="Text Fields (Add multiple)")
        self.text_fields_frame.grid(row=5, column=0, columnspan=3, padx=5, pady=5, sticky="ew")
        ttk.Button(self.text_fields_frame, text="Add Text Field", command=self.add_text_field).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.fields_container = ttk.Frame(self.text_fields_frame)
        self.fields_container.grid(row=1, column=0, columnspan=3, sticky="ew")
        self.add_text_field()  # Add one by default
    
    def add_text_field(self):
        # Add a new text field row
        row = len(self.text_fields)
        field = {
            "column": tk.StringVar(),
            "x": tk.IntVar(value=0),
            "y": tk.IntVar(value=0),
            "font_size": tk.IntVar(value=40),
            "color": (0, 0, 0),
            "color_btn": None,
            "color_entry": None,  # New: entry for color code
            "font_style": tk.StringVar(value="Regular"),  # Default style
            "underline": tk.BooleanVar(value=False),      # Underline option
            "bold": tk.BooleanVar(value=False),          # Bold option
            "custom_text": tk.StringVar(),                # For custom text
            "alignment": tk.StringVar(value="Left")       # Text alignment
        }
        frame = ttk.Frame(self.fields_container)
        frame.grid(row=row, column=0, sticky="ew", pady=2)
        
        # Row 1: Column selector, position and basic settings
        # Column selector
        col_cb = ttk.Combobox(frame, width=12, textvariable=field["column"])
        col_cb.grid(row=0, column=0, padx=2)
        
        # X/Y
        ttk.Label(frame, text="X:").grid(row=0, column=1)
        x_spin = ttk.Spinbox(frame, from_=0, to=3000, textvariable=field["x"], width=5, 
                             command=lambda: self.trigger_preview_update())
        x_spin.grid(row=0, column=2)
        x_spin.bind("<KeyRelease>", lambda e: self.trigger_preview_update())
        
        ttk.Label(frame, text="Y:").grid(row=0, column=3)
        y_spin = ttk.Spinbox(frame, from_=0, to=3000, textvariable=field["y"], width=5,
                             command=lambda: self.trigger_preview_update())
        y_spin.grid(row=0, column=4)
        y_spin.bind("<KeyRelease>", lambda e: self.trigger_preview_update())
        
        # Font size
        ttk.Label(frame, text="Font:").grid(row=0, column=5)
        font_spin = ttk.Spinbox(frame, from_=8, to=100, textvariable=field["font_size"], width=5,
                                command=lambda: self.trigger_preview_update())
        font_spin.grid(row=0, column=6)
        font_spin.bind("<KeyRelease>", lambda e: self.trigger_preview_update())
        
        # Color
        color_btn = ttk.Button(frame, text="Color", command=lambda f=field: self.choose_field_color(f))
        color_btn.grid(row=0, column=7, padx=2)
        field["color_btn"] = color_btn
        
        # Color code entry
        color_entry = ttk.Entry(frame, width=10)
        color_entry.insert(0, "#000000")
        color_entry.grid(row=0, column=8, padx=2)
        color_entry.bind("<KeyRelease>", lambda e, f=field: self.update_color_from_entry(f))
        field["color_entry"] = color_entry
        
        # Row 2: Font style options
        style_frame = ttk.Frame(frame)
        style_frame.grid(row=1, column=0, columnspan=8, sticky="w", pady=2)
        
        # Font style dropdown
        ttk.Label(style_frame, text="Style:").grid(row=0, column=0, padx=2)
        style_cb = ttk.Combobox(style_frame, width=10, textvariable=field["font_style"], values=self.font_styles,
                                state="readonly")
        style_cb.grid(row=0, column=1, padx=2)
        style_cb.bind("<<ComboboxSelected>>", lambda e: self.trigger_preview_update())
        
        # Text alignment dropdown
        ttk.Label(style_frame, text="Align:").grid(row=0, column=2, padx=2)
        align_cb = ttk.Combobox(style_frame, width=8, textvariable=field["alignment"], values=self.text_alignments,
                                state="readonly")
        align_cb.grid(row=0, column=3, padx=2)
        align_cb.bind("<<ComboboxSelected>>", lambda e: self.trigger_preview_update())
        
        # Underline option
        underline_check = ttk.Checkbutton(style_frame, text="Underline", variable=field["underline"],
                                          command=lambda: self.trigger_preview_update())
        underline_check.grid(row=0, column=4, padx=5)

        # Bold option
        bold_check = ttk.Checkbutton(style_frame, text="Bold", variable=field["bold"],
                                    command=lambda: self.trigger_preview_update())
        bold_check.grid(row=0, column=5, padx=5)

        # Custom text option
        ttk.Label(style_frame, text="Custom Text:").grid(row=0, column=6, padx=2)
        custom_entry = ttk.Entry(style_frame, width=15, textvariable=field["custom_text"])
        custom_entry.grid(row=0, column=7, padx=2)
        custom_entry.bind("<KeyRelease>", lambda e: self.trigger_preview_update())
        ttk.Label(style_frame, text="(Leave empty to use column value)").grid(row=0, column=8, padx=2)
        
        # Remove button
        if row > 0:
            ttk.Button(frame, text="Remove", command=lambda f=frame, i=row: self.remove_text_field(f, i)).grid(row=0, column=10, padx=2, rowspan=2)
        
        self.text_fields.append(field)
        self.text_field_frames.append(frame)
        self.update_text_field_columns()
        self.trigger_preview_update()

    def remove_text_field(self, frame, idx):
        frame.destroy()
        del self.text_fields[idx]
        del self.text_field_frames[idx]
        # Re-grid remaining frames
        for i, f in enumerate(self.text_field_frames):
            f.grid(row=i, column=0, sticky="ew", pady=2)
        self.trigger_preview_update()

    def update_text_field_columns(self):
        # Update column comboboxes with CSV columns
        columns = []
        try:
            if self.csv_file_path:
                df = pd.read_csv(self.csv_file_path)
                columns = df.columns.tolist()
        except Exception:
            pass
        for field in self.text_fields:
            cb = None
            for widget in field["color_btn"].master.winfo_children():
                if isinstance(widget, ttk.Combobox):
                    cb = widget
                    break
            if cb:
                cb["values"] = columns
                if columns and not field["column"].get():
                    field["column"].set(columns[0])

    def update_color_from_entry(self, field):
        """Update color from the entry field (supports hex and RGB formats)"""
        color_text = field["color_entry"].get().strip()
        try:
            # Try hex format first (#RRGGBB or RRGGBB)
            if color_text.startswith('#'):
                hex_color = color_text
            elif len(color_text) == 6 and all(c in '0123456789ABCDEFabcdef' for c in color_text):
                hex_color = '#' + color_text
            # Try RGB format (r,g,b)
            elif ',' in color_text:
                rgb_parts = [int(x.strip()) for x in color_text.split(',')]
                if len(rgb_parts) == 3 and all(0 <= x <= 255 for x in rgb_parts):
                    field["color"] = tuple(rgb_parts)
                    hex_color = '#{:02x}{:02x}{:02x}'.format(*rgb_parts)
                    field["color_btn"].configure(text=f"Color: {hex_color}")
                    self.trigger_preview_update()
                    return
                else:
                    return  # Invalid RGB values
            else:
                return  # Invalid format
            
            # Convert hex to RGB
            rgb_color = tuple(int(hex_color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
            field["color"] = rgb_color
            field["color_btn"].configure(text=f"Color: {hex_color.upper()}")
            self.trigger_preview_update()
        except (ValueError, IndexError):
            # Invalid color format, ignore
            pass

    def choose_field_color(self, field):
        color = colorchooser.askcolor(title="Choose Text Color")
        if color[1]:
            rgb_color = tuple(int(color[1].lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
            field["color"] = rgb_color
            field["color_btn"].configure(text=f"Color: {color[1]}")
            # Update the entry field with the selected color
            field["color_entry"].delete(0, tk.END)
            field["color_entry"].insert(0, color[1].upper())
            self.trigger_preview_update()

    def browse_csv(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if file_path:
            self.csv_file_path = file_path
            self.csv_path_entry.delete(0, tk.END)
            self.csv_path_entry.insert(0, file_path)
            self.load_csv_columns()
            self.update_text_field_columns()
            self.trigger_preview_update()

    def load_csv_columns(self):
        try:
            df = pd.read_csv(self.csv_file_path)
            columns = df.columns.tolist()
            self.column_combobox['values'] = columns
            if columns:
                self.column_combobox.current(0)
        except Exception as e:
            messagebox.showerror("Error", f"Error loading CSV: {str(e)}")
            print(f"Error loading CSV: {e}")
    
    def browse_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.gif")])
        if file_path:
            self.image_file_path = file_path
            self.image_path_entry.delete(0, tk.END)
            self.image_path_entry.insert(0, file_path)
            self.load_template_image()
    
    def browse_font(self):
        file_path = filedialog.askopenfilename(filetypes=[("Font files", "*.ttf")])
        if file_path:
            self.font_file_path = file_path
            self.font_path_entry.delete(0, tk.END)
            self.font_path_entry.insert(0, file_path)
            self.trigger_preview_update()
    
    def browse_output(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.output_folder = folder_path
            self.output_path_entry.delete(0, tk.END)
            self.output_path_entry.insert(0, folder_path)
    
    def load_template_image(self):
        try:
            img = Image.open(self.image_file_path)
            self.template_image = img
            self.update_preview()
        except Exception as e:
            messagebox.showerror("Error", f"Error loading image: {str(e)}")
            print(f"Error loading image: {e}")
    
    def trigger_preview_update(self):
        """Trigger the preview update with a slight delay to prevent excessive updates"""
        self.root.after(100, self.update_preview)
    
    def update_preview(self):
        if not self.template_image:
            return
        preview_img = self.template_image.copy()
        draw = ImageDraw.Draw(preview_img)
        try:
            # Use selected font or default system font
            if self.font_file_path and os.path.exists(self.font_file_path):
                base_font_path = self.font_file_path
            else:
                system_fonts = {
                    "Regular": ["arial.ttf", "calibri.ttf", "times.ttf", "verdana.ttf", "georgia.ttf"],
                    "Bold": ["arialbd.ttf", "calibrib.ttf", "timesbd.ttf", "verdanab.ttf", "georgiab.ttf"],
                    "Italic": ["ariali.ttf", "calibrii.ttf", "timesi.ttf", "verdanai.ttf", "georgiai.ttf"],
                    "Bold Italic": ["arialbi.ttf", "calibriz.ttf", "timesbi.ttf", "verdanaz.ttf", "georgiaz.ttf"]
                }
                base_font_path = None
                
                # Try to find a regular font first as fallback
                for font_name in system_fonts["Regular"]:
                    path = os.path.join("C:\\Windows\\Fonts", font_name)
                    if os.path.exists(path):
                        base_font_path = path
                        break
            
            # Draw all text fields
            for field in self.text_fields:
                # Get font based on style and bold status
                font_style = field["font_style"].get()
                if field["bold"].get() and font_style == "Regular":
                    font_style = "Bold"
                elif field["bold"].get() and font_style == "Italic":
                    font_style = "Bold Italic"
                font_path = self.get_styled_font(base_font_path, font_style)
                
                try:
                    font = ImageFont.truetype(font_path, field["font_size"].get())
                except Exception:
                    # Fallback to default font if style not found
                    font = ImageFont.load_default()
                
                # Get text to display
                display_text = field["custom_text"].get() or field["column"].get() or "Sample"
                
                # Handle alignment
                text_alignment = field["alignment"].get()
                x_position = field["x"].get()
                if text_alignment == "Center" or text_alignment == "Right":
                    text_width = draw.textlength(display_text, font=font)
                    if text_alignment == "Center":
                        x_position = x_position - (text_width // 2)
                    elif text_alignment == "Right":
                        x_position = x_position - text_width
                
                # Draw text
                draw.text(
                    (x_position, field["y"].get()),
                    display_text,
                    font=font,
                    fill=field["color"]
                )
                
                # Draw underline if needed
                if field["underline"].get():
                    text_width = draw.textlength(display_text, font=font)
                    y_position = field["y"].get() + font.getbbox(display_text)[3] + 2
                    if text_alignment == "Left":
                        draw.line(
                            [(x_position, y_position), 
                             (x_position + text_width, y_position)],
                            fill=field["color"],
                            width=max(1, field["font_size"].get() // 20)
                        )
                    elif text_alignment == "Center":
                        draw.line(
                            [(x_position, y_position), 
                             (x_position + text_width, y_position)],
                            fill=field["color"],
                            width=max(1, field["font_size"].get() // 20)
                        )
                    elif text_alignment == "Right":
                        draw.line(
                            [(x_position, y_position), 
                             (x_position + text_width, y_position)],
                            fill=field["color"],
                            width=max(1, field["font_size"].get() // 20)
                        )
                
            # Resize image for preview
            width, height = preview_img.size
            max_size = 400
            ratio = min(max_size/width, max_size/height)
            new_size = (int(width*ratio), int(height*ratio))
            preview_img = preview_img.resize(new_size, Image.LANCZOS)
            self.preview_image = ImageTk.PhotoImage(preview_img)
            self.canvas.config(width=new_size[0], height=new_size[1])
            self.canvas.create_image(0, 0, image=self.preview_image, anchor=tk.NW)
        except Exception as e:
            print(f"Preview error: {e}")
            # Don't show error dialog for live preview updates to avoid excessive popups

    def get_styled_font(self, base_font_path, style):
        """Get appropriate font file for the selected style"""
        if not base_font_path:
            return None
            
        if style == "Regular" or style not in self.font_styles:
            return base_font_path
            
        # For custom font files, try to find corresponding styled versions
        font_dir = os.path.dirname(base_font_path)
        font_name = os.path.basename(base_font_path)
        base_name = os.path.splitext(font_name)[0].lower()
        
        # Common naming patterns for font styles
        style_patterns = {
            "Bold": ["bold", "bd", "b", "-b", "_bold"],
            "Italic": ["italic", "it", "i", "-i", "_italic"],
            "Bold Italic": ["bolditalic", "bi", "z", "-bi", "_bolditalic"]
        }
        
        # Try to find matching styled font
        patterns = style_patterns.get(style, [])
        for pattern in patterns:
            # Try different naming conventions
            styled_paths = [
                os.path.join(font_dir, f"{base_name}{pattern}.ttf"),
                os.path.join(font_dir, f"{base_name}_{pattern}.ttf"),
                os.path.join(font_dir, f"{base_name}-{pattern}.ttf")
            ]
            for path in styled_paths:
                if os.path.exists(path):
                    return path
        
        # If in Windows fonts directory, try common system fonts
        if "windows\\fonts" in base_font_path.lower():
            system_fonts = {
                "Bold": ["arialbd.ttf", "calibrib.ttf", "timesbd.ttf"],
                "Italic": ["ariali.ttf", "calibrii.ttf", "timesi.ttf"],
                "Bold Italic": ["arialbi.ttf", "calibriz.ttf", "timesbi.ttf"]
            }
            
            for font_file in system_fonts.get(style, []):
                path = os.path.join("C:\\Windows\\Fonts", font_file)
                if os.path.exists(path):
                    return path
                    
        # Return original font if no styled version found
        return base_font_path

    def generate_all(self):
        if not self.csv_file_path or not self.image_file_path:
            messagebox.showerror("Error", "CSV file and image template are required.")
            return
        if not self.output_folder:
            self.output_folder = os.path.dirname(self.csv_file_path)
        try:
            df = pd.read_csv(self.csv_file_path)
            # Prepare font path
            if self.font_file_path and os.path.exists(self.font_file_path):
                base_font_path = self.font_file_path
            else:
                system_fonts = ["arial.ttf", "calibri.ttf", "times.ttf", "verdana.ttf", "georgia.ttf"]
                base_font_path = None
                for font_name in system_fonts:
                    path = os.path.join("C:\\Windows\\Fonts", font_name)
                    if os.path.exists(path):
                        base_font_path = path
                        break
                if not base_font_path:
                    messagebox.showerror("Error", "No suitable font found. Please select a font file.")
                    return
            
            output_folder = os.path.join(self.output_folder, "certificates")
            os.makedirs(output_folder, exist_ok=True)
            
            # Generate certificates
            for idx, row in df.iterrows():
                try:
                    img = Image.open(self.image_file_path, mode='r')
                    draw = ImageDraw.Draw(img)
                    
                    for field in self.text_fields:
                        col = field["column"].get()
                        
                        # Determine the text to display
                        if field["custom_text"].get():
                            # Use custom text if provided
                            text = field["custom_text"].get()
                        elif col and col in df.columns:
                            # Use column value from CSV
                            text = str(row[col])
                        else:
                            # Skip if no valid text
                            continue
                        
                        # Get appropriate font based on style and bold status
                        font_style = field["font_style"].get()
                        if field["bold"].get() and font_style == "Regular":
                            font_style = "Bold"
                        elif field["bold"].get() and font_style == "Italic":
                            font_style = "Bold Italic"
                        font_path = self.get_styled_font(base_font_path, font_style)
                        
                        try:
                            font = ImageFont.truetype(font_path, field["font_size"].get())
                        except Exception:
                            # Fallback to default font
                            font = ImageFont.load_default()
                        
                        # Handle alignment
                        text_alignment = field["alignment"].get()
                        x_position = field["x"].get()
                        if text_alignment == "Center" or text_alignment == "Right":
                            text_width = draw.textlength(text, font=font)
                            if text_alignment == "Center":
                                x_position = x_position - (text_width // 2)
                            elif text_alignment == "Right":
                                x_position = x_position - text_width
                        
                        # Draw the text
                        draw.text(
                            (x_position, field["y"].get()),
                            text,
                            font=font,
                            fill=field["color"]
                        )
                        
                        # Add underline if selected
                        if field["underline"].get():
                            text_width = draw.textlength(text, font=font)
                            y_position = field["y"].get() + font.getbbox(text)[3] + 2
                            draw.line(
                                [(x_position, y_position), 
                                 (x_position + text_width, y_position)],
                                fill=field["color"],
                                width=max(1, field["font_size"].get() // 20)
                            )
                    
                    # Use name column as filename if available, otherwise use index
                    name_col = self.column_combobox.get()
                    if name_col and name_col in df.columns:
                        filename = str(row[name_col])
                        safe_name = "".join([c if c.isalnum() else "_" for c in filename])
                    else:
                        safe_name = f"certificate_{idx}"
                    
                    certificate_path = os.path.join(output_folder, f"{safe_name}.png")
                    img.save(certificate_path)
                
                except Exception as e:
                    print(f"Error processing row {idx}: {str(e)}")
            
            messagebox.showinfo("Success", f"Generated {len(df)} certificates in {output_folder}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate certificates: {str(e)}")
            print(f"Error generating certificates: {e}")
    
    def create_preview_section(self):
        self.canvas = tk.Canvas(self.right_frame, bg="white", width=400, height=400)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Remove Update Preview button since we're doing live updates now
        # Instead, add a help message
        ttk.Label(self.right_frame, text="Live Preview - Changes update automatically", 
                  foreground="blue").pack(pady=5)

    def create_action_buttons(self):
        btn_frame = ttk.Frame(self.root)
        btn_frame.grid(row=1, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Generate All", command=self.generate_all).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Exit", command=self.root.destroy).pack(side=tk.LEFT, padx=10)

def show_error_and_exit(error_msg):
    """Display error message in GUI if possible, otherwise in console, and exit"""
    try:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()  # Hide the main window
        messagebox.showerror("Error", error_msg)
        root.destroy()
    except:
        print(f"ERROR: {error_msg}")
    sys.exit(1)

if __name__ == "__main__":
    # Check for required libraries
    try:
        # Check PIL/Pillow
        from PIL import Image, ImageDraw, ImageFont, ImageTk
        
        # Check pandas
        import pandas as pd
        
    except ImportError as e:
        show_error_and_exit(f"Missing required library: {str(e)}.\n\nPlease install the required packages using:\npip install -r requirements.txt")
    
    try:
        root = tk.Tk()
        app = EventPassGeneratorApp(root)
        root.mainloop()
    except Exception as e:
        show_error_and_exit(f"Application error: {str(e)}")