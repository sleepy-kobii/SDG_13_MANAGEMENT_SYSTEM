"""Dashboard screen showing quick access to climate actions.

This module defines the main dashboard window that appears after
login. It greets the user, shows basic identity info, and provides
buttons to navigate to action plans, goals, and completed items.
"""

import os
import subprocess
import sys

import customtkinter as ctk

from data_manager import get_user_profile

APP_DIR = os.path.dirname(os.path.abspath(__file__))
HOME_SCRIPT = os.path.join(APP_DIR, "home.py")
LOGIN_SCRIPT = os.path.join(APP_DIR, "loginn.py")
PROFILE_SCRIPT = os.path.join(APP_DIR, "profile.py")
ACTION_SCRIPT = os.path.join(APP_DIR, "action_plans.py")
GOALS_SCRIPT = os.path.join(APP_DIR, "user_goals.py") 
COMPLETED_SCRIPT = os.path.join(APP_DIR, "completed.py")

ctk.set_appearance_mode("light")


def launch(script: str, *args: str) -> None:
    """Open another Python script from this app as a new window."""

    subprocess.Popen([sys.executable, script, *args], cwd=APP_DIR)


class DashboardApp(ctk.CTk):
    """Main dashboard window for navigating climate action features."""

    def __init__(self, username: str, email: str = "") -> None:
        """Create the dashboard layout and load basic user info."""

        super().__init__()
        self.username = username

        # Pull profile so we can show stored email if not passed in.
        profile = get_user_profile(username) or {}
        self.email = email or profile.get("email", "")

        # Base window configuration
        self.title("Climate Action Dashboard")
        self.geometry("460x720+320+40")
        self.resizable(True, True)
        self.configure(fg_color="white")
        self.menu_open = False

        # Main container fills the entire root window
        self.container = ctk.CTkFrame(self, fg_color="white")
        self.container.place(x=0, y=0, relwidth=1, relheight=1)

        # Card‑style frame for dashboard content
        main_card = ctk.CTkFrame(self.container, width=400, height=660, corner_radius=24, fg_color="white")
        main_card.place(relx=0.5, rely=0.5, anchor="center")
        self.main_card = main_card

        # Purple header bar with user info
        header = ctk.CTkFrame(main_card, width=400, height=200, fg_color="#7b2cbf", corner_radius=24)
        header.place(x=0, y=0)

        # Button to open the side navigation menu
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

        # Basic user greeting text
        ctk.CTkLabel(header, text="Welcome", font=("Segoe UI", 14), text_color="white").place(x=24, y=80)
        ctk.CTkLabel(header, text=self.username, font=("Segoe UI", 22, "bold"), text_color="white").place(x=24, y=108)
        ctk.CTkLabel(header, text=self.email or "Email", font=("Segoe UI", 12), text_color="white").place(x=24, y=142)
        ctk.CTkLabel(header, text="🌍", font=("Segoe UI", 48), text_color="white").place(relx=0.85, rely=0.4, anchor="center")

        # Central buttons area for quick navigation
        btn_frame = ctk.CTkFrame(main_card, fg_color="transparent")
        btn_frame.place(relx=0.5, rely=0.55, anchor="center")

        # Go to action plans screen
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

        # Go to goals screen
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

        # Go to completed items screen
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

        # Will hold the slide‑out side menu when opened
        self.menu_panel = None

    def toggle_menu(self) -> None:
        """Show or hide the slide‑out side menu panel."""

        # If menu is visible, hide it and reset state
        if self.menu_open and self.menu_panel:
            self.menu_panel.place_forget()
            self.menu_panel = None
            self.menu_open = False
        else:
            # Create side panel anchored to the left
            self.menu_panel = ctk.CTkFrame(self.container, width=240, fg_color="white", corner_radius=0)
            self.menu_panel.place(x=0, y=0, relheight=1)

            # Top header bar for the menu
            header_frame = ctk.CTkFrame(self.menu_panel, fg_color="#7b2cbf", height=60)
            header_frame.pack(fill="x", padx=0, pady=0)
            header_frame.pack_propagate(False)

            ctk.CTkLabel(
                header_frame,
                text="MENU",
                font=("Segoe UI", 18, "bold"),
                text_color="white",
            ).pack(side="left", padx=20, pady=15)

            # Close (X) button for collapsing the menu
            close_btn = ctk.CTkButton(
                header_frame,
                text="✖",
                font=("Segoe UI", 16, "bold"),
                fg_color="transparent",
                hover_color="#6a1b9a",
                width=36,
                height=36,
                command=self.toggle_menu,
            )
            close_btn.pack(side="right", padx=16, pady=12)

            # User summary card inside the menu
            user_frame = ctk.CTkFrame(self.menu_panel, fg_color="#f3f0ff", corner_radius=12)
            user_frame.pack(fill="x", padx=16, pady=(10, 24))

            ctk.CTkLabel(user_frame, text="👤", font=("Segoe UI", 28), text_color="#7b2cbf").pack(pady=(12, 5))

            ctk.CTkLabel(
                user_frame,
                text=self.username,
                font=("Segoe UI", 13, "bold"),
                text_color="#333333",
            ).pack(pady=(0, 2))

            ctk.CTkLabel(
                user_frame,
                text=self.email or "No email",
                font=("Segoe UI", 9),
                text_color="#666666",
            ).pack(pady=(0, 12))

            # Navigation buttons inside the menu
            nav_frame = ctk.CTkFrame(self.menu_panel, fg_color="transparent")
            nav_frame.pack(fill="x", padx=16, pady=10)

            ctk.CTkButton(
                nav_frame,
                text="👤  Profile",
                font=("Segoe UI", 13, "bold"),
                fg_color="#7b2cbf",
                hover_color="#6a1b9a",
                height=42,
                anchor="w",
                command=self.open_profile,
            ).pack(fill="x", pady=6)

            ctk.CTkButton(
                nav_frame,
                text="🏠  Home",
                font=("Segoe UI", 13, "bold"),
                fg_color="#7b2cbf",
                hover_color="#6a1b9a",
                height=42,
                anchor="w",
                command=self.open_home,
            ).pack(fill="x", pady=6)

            ctk.CTkButton(
                nav_frame,
                text="🚪  Logout",
                font=("Segoe UI", 13, "bold"),
                fg_color="#d32f2f",
                hover_color="#b71c1c",
                height=42,
                anchor="w",
                command=self.logout,
            ).pack(fill="x", pady=20)

            self.menu_open = True
            self.menu_panel.lift()

    def open_profile(self) -> None:
        """Close dashboard and open the profile screen."""

        if self.menu_panel:
            self.menu_panel.place_forget()
        self.destroy()
        launch(PROFILE_SCRIPT, self.username)

    def open_home(self) -> None:
        """Return to the home hub screen."""

        if self.menu_panel:
            self.menu_panel.place_forget()
        self.destroy()
        launch(HOME_SCRIPT, self.username)

    def logout(self) -> None:
        """Log the user out and return to the login screen."""

        if self.menu_panel:
            self.menu_panel.place_forget()
        self.destroy()
        launch(LOGIN_SCRIPT)

    def open_actions(self) -> None:
        """Navigate to the action plans window."""

        self.destroy()
        launch(ACTION_SCRIPT, self.username)

    def open_goals(self) -> None:
        """Navigate to the user goals window."""

        self.destroy()
        launch(GOALS_SCRIPT, self.username)

    def open_completed(self) -> None:
        """Navigate to the list of completed items."""

        self.destroy()
        launch(COMPLETED_SCRIPT, self.username)


if __name__ == "__main__":
    # Allow running the dashboard directly for quick testing/demo.
    args = sys.argv[1:]
    username = args[0] if args else "Guest"
    email = args[1] if len(args) > 1 else ""
    app = DashboardApp(username, email)
    app.mainloop()