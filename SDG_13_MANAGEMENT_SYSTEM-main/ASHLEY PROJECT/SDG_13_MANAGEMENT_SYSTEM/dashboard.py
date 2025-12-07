import os
import subprocess
import sys

import customtkinter as ctk

# In dashboard.py
from data_manager import get_user_profile  # ✅ This is fine

APP_DIR = os.path.dirname(os.path.abspath(__file__))
HOME_SCRIPT = os.path.join(APP_DIR, "home.py")
LOGIN_SCRIPT = os.path.join(APP_DIR, "loginn.py")
PROFILE_SCRIPT = os.path.join(APP_DIR, "profile.py")
ACTION_SCRIPT = os.path.join(APP_DIR, "action_plans.py")
GOALS_SCRIPT = os.path.join(APP_DIR, "user_goals.py")
COMPLETED_SCRIPT = os.path.join(APP_DIR, "completed.py")

ctk.set_appearance_mode("light")


def launch(script: str, *args: str) -> None:
    subprocess.Popen([sys.executable, script, *args], cwd=APP_DIR)


class DashboardApp(ctk.CTk):
    def __init__(self, username: str, email: str = "") -> None:
        super().__init__()
        self.username = username
        profile = get_user_profile(username) or {}
        self.email = email or profile.get("email", "")

        self.title("Climate Action Dashboard")
        self.geometry("460x720+320+40")
        self.resizable(True, True)
        self.configure(fg_color="white")  # White background to match the card
        self.menu_open = False

        # Overlay frame to close menu when clicking outside (white to blend)
        self.overlay = ctk.CTkFrame(self, fg_color="white")
        self.overlay.place_forget()

        main_card = ctk.CTkFrame(self, width=400, height=660, corner_radius=24, fg_color="white")
        main_card.place(relx=0.5, rely=0.5, anchor="center")

        header = ctk.CTkFrame(main_card, width=400, height=200, fg_color="#7b2cbf", corner_radius=24)
        header.place(x=0, y=0)

        menu_btn = ctk.CTkButton(
            header,
            text="☰",
            font=("Segoe UI", 22),
            fg_color="transparent",
            hover_color="#6a1b9a",
            width=40,
            height=40,
            command=self.toggle_menu,
        )
        menu_btn.place(x=24, y=24)

        ctk.CTkLabel(header, text="Welcome", font=("Segoe UI", 14), text_color="white").place(x=24, y=80)
        ctk.CTkLabel(header, text=self.username, font=("Segoe UI", 22, "bold"), text_color="white").place(x=24, y=108)
        ctk.CTkLabel(header, text=self.email or "Email", font=("Segoe UI", 12), text_color="white").place(x=24, y=142)
        ctk.CTkLabel(header, text="🌍", font=("Segoe UI", 48), text_color="white").place(relx=0.85, rely=0.4, anchor="center")

        btn_frame = ctk.CTkFrame(main_card, fg_color="transparent")
        btn_frame.place(relx=0.5, rely=0.55, anchor="center")

        ctk.CTkButton(
            btn_frame,
            text="🏁  Action Plans",
            font=("Segoe UI", 16, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=320,
            height=56,
            corner_radius=28,
            command=self.open_actions,
        ).pack(pady=12)

        ctk.CTkButton(
            btn_frame,
            text="🎯  Goals",
            font=("Segoe UI", 16, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=320,
            height=56,
            corner_radius=28,
            command=self.open_goals,
        ).pack(pady=12)

        ctk.CTkButton(
            btn_frame,
            text="✅  Completed",
            font=("Segoe UI", 16, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=320,
            height=56,
            corner_radius=28,
            command=self.open_completed,
        ).pack(pady=12)

        self.menu_panel = ctk.CTkFrame(self, width=220, fg_color="white")
        self.menu_panel.place(x=-220, y=0, relheight=1)

        ctk.CTkButton(
            self.menu_panel,
            text="✖",
            font=("Segoe UI", 20),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=36,
            height=36,
            command=self.toggle_menu,
        ).pack(anchor="ne", padx=16, pady=16)

        user_frame = ctk.CTkFrame(self.menu_panel, fg_color="#f3f0ff", corner_radius=16)
        user_frame.pack(fill="x", padx=16, pady=(0, 24))
        ctk.CTkLabel(user_frame, text="👤", font=("Segoe UI", 28), text_color="#7b2cbf").pack(side="left", padx=12, pady=12)
        text_block = ctk.CTkFrame(user_frame, fg_color="transparent")
        text_block.pack(side="left", padx=4)
        ctk.CTkLabel(text_block, text=self.username, font=("Segoe UI", 13, "bold"), text_color="#3a3a3a").pack(anchor="w")
        ctk.CTkLabel(text_block, text=self.email or "No email", font=("Segoe UI", 11), text_color="#6b6b6b").pack(anchor="w")

        ctk.CTkButton(
            self.menu_panel,
            text="👤  Profile",
            font=("Segoe UI", 13, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            anchor="w",
            command=self.open_profile,
        ).pack(fill="x", padx=16, pady=6)

        ctk.CTkButton(
            self.menu_panel,
            text="🏠  Home",
            font=("Segoe UI", 13, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            anchor="w",
            command=self.open_home,
        ).pack(fill="x", padx=16, pady=6)

        ctk.CTkButton(
            self.menu_panel,
            text="🚪  Logout",
            font=("Segoe UI", 13, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            anchor="w",
            command=self.logout,
        ).pack(fill="x", padx=16, pady=24)

    def toggle_menu(self) -> None:
        if self.menu_open:
            # Close menu
            self.menu_panel.place_configure(x=-220)
            self.overlay.place_forget()
            self.menu_open = False
        else:
            # Open menu
            self.overlay.place(x=0, y=0, relwidth=1, relheight=1)
            self.overlay.bind("<Button-1>", lambda e: self.toggle_menu())
            self.menu_panel.lift()
            self.menu_panel.place_configure(x=0)
            self.menu_open = True

    def open_profile(self) -> None:
        launch(PROFILE_SCRIPT, self.username)
        self.after(100, self.destroy)

    def open_home(self) -> None:
        launch(HOME_SCRIPT, self.username)
        self.after(100, self.destroy)

    def logout(self) -> None:
        launch(LOGIN_SCRIPT)
        self.after(100, self.destroy)

    def open_actions(self) -> None:
        launch(ACTION_SCRIPT, self.username)
        self.after(100, self.destroy)

    def open_goals(self) -> None:
        launch(GOALS_SCRIPT, self.username)
        self.after(100, self.destroy)

    def open_completed(self) -> None:
        launch(COMPLETED_SCRIPT, self.username)
        self.after(100, self.destroy)


if __name__ == "__main__":
    args = sys.argv[1:]
    username = args[0] if args else "Guest"
    email = args[1] if len(args) > 1 else ""
    app = DashboardApp(username, email)
    app.mainloop()