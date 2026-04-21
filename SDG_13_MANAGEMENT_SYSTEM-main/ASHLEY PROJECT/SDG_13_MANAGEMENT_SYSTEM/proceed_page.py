import customtkinter as ctk
from PIL import Image
import subprocess
import sys
import os

# Ensure correct working directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Set appearance
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class ProceedPage(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Proceed")
        self.geometry("500x700+300+50")   # Normal window size & position
        self.resizable(True, True)         # ✅ Enables Minimize & Maximize

        # Main purple frame (centered)
        main_frame = ctk.CTkFrame(
            self,
            width=400,
            height=600,
            corner_radius=20,
            fg_color="#6a1b9a"
        )
        main_frame.place(relx=0.5, rely=0.5, anchor="center")

        # Load and display leaf icon (optional)
        try:
            leaf1_img = Image.open("leaf1.png")
            self.leaf_icon = ctk.CTkImage(light_image=leaf1_img, dark_image=leaf1_img, size=(80, 80))
            leaf_label = ctk.CTkLabel(main_frame, image=self.leaf_icon, text="")
            leaf_label.place(relx=0.5, y=150, anchor="center")
        except Exception as e:
            print("Warning: 'leaf.png' not found. Skipping icon.")

        # SDG Label
        sdg_label = ctk.CTkLabel(
            main_frame,
            text="SDG 13 – Action Management System",
            font=("Helvetica", 16, "bold"),
            text_color="white"
        )
        sdg_label.place(relx=0.5, y=250, anchor="center")

        # Proceed Button
        proceed_btn = ctk.CTkButton(
            main_frame,
            text="Proceed",
            font=("Helvetica", 14, "bold"),
            fg_color="white",
            text_color="#6a1b9a",
            hover_color="#f0f0f0",
            corner_radius=25,
            width=150,
            height=40,
            command=self.on_proceed
        )
        proceed_btn.place(relx=0.5, y=350, anchor="center")

    def on_proceed(self):
        self.destroy()
        # Launch signup.py in a new process (safe and clean)
        subprocess.Popen([sys.executable, "signup.py"])

if __name__ == "__main__":
    app = ProceedPage()
    app.mainloop()              