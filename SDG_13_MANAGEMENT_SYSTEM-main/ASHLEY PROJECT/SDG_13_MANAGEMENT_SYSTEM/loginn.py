import customtkinter as ctk
from tkinter import messagebox
import subprocess
import sys
from PIL import Image, ImageTk

from data_manager import authenticate_user

ctk.set_appearance_mode("light")

class LoginApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Login")
        self.geometry("400x650+300+50")
        self.resizable(True, True)

        # Main card
        main_card = ctk.CTkFrame(
            self,
            width=350,
            height=600,
            corner_radius=20,
            fg_color="white",
            border_width=1,
            border_color="#ddd"
        )
        main_card.place(relx=0.5, rely=0.5, anchor="center")

        # Purple header
        header = ctk.CTkFrame(main_card, width=350, height=80, corner_radius=15, fg_color="#7b2cbf")
        header.place(x=0, y=0)
        ctk.CTkLabel(
            header,
            text="Welcome back",
            font=("Segoe UI", 16, "bold"),
            text_color="white"
        ).place(relx=0.5, rely=0.5, anchor="center")

        # Logo (centered under header)
        try:
            logo_img = Image.open("leaf.png").resize((80, 80), Image.LANCZOS)
            logo_ctk = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=(80, 80))
            logo_label = ctk.CTkLabel(
                main_card,
                image=logo_ctk,
                text="",
                fg_color="transparent"
            )
            logo_label.image = logo_ctk
            logo_label.place(relx=0.5, y=140, anchor="center")
        except:
            ctk.CTkLabel(
                main_card,
                text="🌿",
                font=("Arial", 40),
                text_color="#7b2cbf",
                fg_color="transparent"
            ).place(relx=0.5, y=120, anchor="center")

        # Form container
        form_frame = ctk.CTkFrame(main_card, fg_color="transparent", width=300, height=200)
        form_frame.place(relx=0.5, y=180, anchor="n")

        # Username
        ctk.CTkLabel(form_frame, text="Username", font=("Segoe UI", 12), text_color="gray").place(x=0, y=0)
        self.user = ctk.CTkEntry(
            form_frame,
            width=290,
            height=40,
            font=("Segoe UI", 13),
            placeholder_text="Enter your username"
        )
        self.user.place(x=0, y=25)

        # Password
        ctk.CTkLabel(form_frame, text="Password", font=("Segoe UI", 12), text_color="gray").place(x=0, y=70)
        self.password = ctk.CTkEntry(
            form_frame,
            width=290,
            height=40,
            font=("Segoe UI", 13),
            show="*",
            placeholder_text="Enter your password"
        )
        self.password.place(x=0, y=95)

        # Sign In Button
        ctk.CTkButton(
            main_card,
            text="Sign In",
            font=("Segoe UI", 14, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=290,
            height=45,
            corner_radius=25,
            command=self.sign_in
        ).place(relx=0.5, y=380, anchor="center")

        # Sign Up link
        signup_text = ctk.CTkLabel(
            main_card,
            text="Don't have an account?",
            font=("Segoe UI", 12),
            text_color="gray"
        )
        signup_text.place(relx=0.5, y=440, anchor="center")

        signup_btn = ctk.CTkButton(
            main_card,
            text="Sign Up",
            font=("Segoe UI", 12, "underline"),
            fg_color="transparent",
            hover_color="lightgray",
            text_color="#7b2cbf",
            command=self.signup
        )
        signup_btn.place(relx=0.5, y=470, anchor="center")

    def sign_in(self):
        username = self.user.get().strip()
        passwrd = self.password.get().strip()

        if not username or not passwrd:
            messagebox.showerror("Invalid", "Username and Password are required")
            return

        try:
            if authenticate_user(username, passwrd):
                messagebox.showinfo("Success", "Welcome!")
                self.destroy()
                subprocess.Popen([sys.executable, "dashboard.py", username])
            else:
                messagebox.showerror("Invalid", "Invalid username or password")
        except Exception as exc:
            messagebox.showerror("Error", f"Login failed: {exc}")

    def signup(self):
        self.destroy()
        subprocess.Popen([sys.executable, "signup.py"])

if __name__ == "__main__":
    app = LoginApp()
    app.mainloop()