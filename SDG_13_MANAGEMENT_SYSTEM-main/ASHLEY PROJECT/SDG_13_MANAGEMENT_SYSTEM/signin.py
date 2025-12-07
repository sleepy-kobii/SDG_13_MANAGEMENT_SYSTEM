import customtkinter as ctk
from tkinter import messagebox
import subprocess
import sys
from PIL import Image, ImageTk

ctk.set_appearance_mode("light")

from data_manager import register_user

class SignUpApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Create Account")
        self.geometry("400x650+300+50")
        self.resizable(True, True)

        # Main card
        self.main_card = ctk.CTkFrame(
            self,
            width=400,
            height=600,
            corner_radius=20,
            fg_color="white",
            border_width=1,
            border_color="#ddd"
        )
        self.main_card.place(relx=0.5, rely=0.5, anchor="center")

        # Purple header
        header = ctk.CTkFrame(self.main_card, width=350, height=80, corner_radius=15, fg_color="#7b2cbf")
        header.place(x=0, y=0)
        ctk.CTkLabel(
            header,
            text="Create Account",
            font=("Segoe UI", 16, "bold"),
            text_color="white"
        ).place(relx=0.5, rely=0.5, anchor="center")

        # Logo (centered under header)
        try:
            logo_img = Image.open("leaf.png").resize((80, 80), Image.LANCZOS)
            logo_ctk = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=(80, 80))
            logo_label = ctk.CTkLabel(
                self.main_card,
                image=logo_ctk,
                text="",
                fg_color="transparent"
            )
            logo_label.image = logo_ctk
            logo_label.place(relx=0.5, y=120, anchor="center")
        except:
            ctk.CTkLabel(
                self.main_card,
                text="🌿",
                font=("Arial", 40),
                text_color="#7b2cbf",
                fg_color="transparent"
            ).place(relx=0.5, y=120, anchor="center")

        # Form container
        form_frame = ctk.CTkFrame(self.main_card, fg_color="transparent", width=300, height=300)
        form_frame.place(relx=0.5, y=200, anchor="n")

        # Username
        ctk.CTkLabel(form_frame, text="Username", font=("Segoe UI", 12), text_color="gray").place(x=0, y=0)
        self.username = ctk.CTkEntry(form_frame, width=290, height=40, font=("Segoe UI", 13), placeholder_text="Choose a username")
        self.username.place(x=0, y=25)

        # Email
        ctk.CTkLabel(form_frame, text="Email", font=("Segoe UI", 12), text_color="gray").place(x=0, y=70)
        self.email = ctk.CTkEntry(form_frame, width=290, height=40, font=("Segoe UI", 13), placeholder_text="Enter your email")
        self.email.place(x=0, y=95)

        # Password
        ctk.CTkLabel(form_frame, text="Password", font=("Segoe UI", 12), text_color="gray").place(x=0, y=140)
        self.password = ctk.CTkEntry(form_frame, width=290, height=40, font=("Segoe UI", 13), show="*", placeholder_text="Enter a password")
        self.password.place(x=0, y=165)

        # Create Account Button
        create_btn = ctk.CTkButton(
            self.main_card,
            text="Create Account",
            font=("Segoe UI", 14, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=290,
            height=45,
            corner_radius=25,
            command=self.sign_up
        )
        create_btn.place(x=30, y=500)

        # Login link — CENTERED
        login_label = ctk.CTkLabel(
            self.main_card,
            text="Already have an account? Login",
            font=("Segoe UI", 12, "underline"),
            text_color="#7b2cbf",
            cursor="hand2"
        )
        login_label.place(relx=0.5, y=560, anchor="center")
        login_label.bind("<Button-1>", lambda e: self.go_to_login())

    # ---------------- LOGIN & SIGNUP LOGIC ----------------

    def sign_up(self):
        username = self.username.get().strip()
        email = self.email.get().strip()
        password = self.password.get().strip()

        if not username or not email or not password:
            messagebox.showerror("Invalid", "All fields are required")
            return

        if len(password) < 4:
            messagebox.showwarning("Weak Password", "Use at least 4 characters")
            return

        try:
            register_user(username, password, email)
            messagebox.showinfo("Success", "Account created successfully!")
            self.destroy()
            subprocess.Popen([sys.executable, "dashboard.py", username])
        except ValueError as exc:
            messagebox.showerror("Error", str(exc))
        except Exception as exc:
            messagebox.showerror("Error", f"Failed to save: {exc}")

    def go_to_login(self):
        self.destroy()
        subprocess.Popen([sys.executable, "loginn.py"])


if __name__ == "__main__":
    app = SignUpApp()
    app.mainloop()
