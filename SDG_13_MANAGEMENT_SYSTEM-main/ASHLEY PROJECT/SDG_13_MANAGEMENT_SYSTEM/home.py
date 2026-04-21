"""Home Hub screen for the Climate Action desktop app.

This module defines the central "home" window which shows a quick
snapshot of the user's climate ideas, goals, and completed items,
and offers navigation to other parts of the system.
"""

from __future__ import annotations

import os
import subprocess
import sys

import customtkinter as ctk

try:
    from data_manager import get_user_stats
except ImportError:  # Fallback keeps the screen functional if data layer is missing
    def get_user_stats(username: str) -> dict:  # type: ignore
        return {
            "renewable": 0,
            "communities": 0,
            "carbon": 0,
            "greener": 0,
            "solutions": 0,
            "actions": 0,
            "goals": 0,
            "completed": 0,
        }


APP_DIR = os.path.dirname(os.path.abspath(__file__))
DASHBOARD_SCRIPT = os.path.join(APP_DIR, "dashboard.py")
CATEGORIES_SCRIPT = os.path.join(APP_DIR, "categories.py")
UPDATE_SCRIPT = os.path.join(APP_DIR, "update_content.py")
DELETE_SCRIPT = os.path.join(APP_DIR, "delete_content.py")

ctk.set_appearance_mode("light")


def launch(script: str, *args: str) -> None:
    """Open another script in this folder as a separate window.

    A small existence check avoids crashing if a script is missing.
    """

    if not os.path.exists(script):
        print(f"Warning: script not found -> {script}")
        return
    subprocess.Popen([sys.executable, script, *args], cwd=APP_DIR)


class HomeApp(ctk.CTk):
    """Main landing hub showing the snapshot tiles and navigation buttons."""

    def __init__(self, username: str) -> None:
        """Build the home UI and load the user's stats."""

        super().__init__()
        self.username = username

        # Configure root window appearance
        self.title("Home Hub")
        self.geometry("460x720+320+40")
        self.resizable(True, True)
        self.configure(fg_color="#ede7f6")

        # Card container that visually separates content from the background
        main_card = ctk.CTkFrame(
            self,
            width=400,
            height=660,
            corner_radius=24,
            fg_color="white",
            border_width=1,
            border_color="#e0e0e0",
        )
        main_card.place(relx=0.5, rely=0.5, anchor="center")
        main_card.grid_rowconfigure(1, weight=1)
        main_card.grid_columnconfigure(0, weight=1)

        # Top header with title and back button
        header = ctk.CTkFrame(main_card, fg_color="#7b2cbf", corner_radius=24)
        header.grid(row=0, column=0, sticky="nsew")
        header.grid_rowconfigure((0, 1), weight=0)
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            header,
            text="←",
            font=("Segoe UI", 18, "bold"),
            fg_color="transparent",
            hover_color="#6a1b9a",
            width=44,
            height=44,
            command=self.go_back,
        ).grid(row=0, column=0, rowspan=2, padx=20, pady=28, sticky="nw")

        ctk.CTkLabel(
            header,
            text="Home Hub",
            font=("Segoe UI", 22, "bold"),
            text_color="white",
        ).grid(row=0, column=1, padx=(0, 24), pady=(32, 4), sticky="w")

        ctk.CTkLabel(
            header,
            text="Manage your climate action updates",
            font=("Segoe UI", 12),
            text_color="white",
        ).grid(row=1, column=1, padx=(0, 24), pady=(0, 24), sticky="w")

        # Stats area summarising user's content across categories
        stats_frame = ctk.CTkFrame(
            main_card,
            corner_radius=18,
            fg_color="#f5f2ff",
            border_width=1,
            border_color="#e8e0ff",
        )
        stats_frame.grid(row=1, column=0, sticky="nsew", padx=24, pady=(24, 18))
        stats_frame.grid_columnconfigure(0, weight=1)

        # Safely obtain user stats; fall back to zeros if something fails
        try:
            stats = get_user_stats(username)
            print(f"DEBUG: Stats loaded: {stats}")
        except Exception as exc:  # Defensive: avoid crashing UI when storage fails
            print(f"Error loading stats: {exc}")
            import traceback

            traceback.print_exc()
            stats = {
                "renewable": 0,
                "communities": 0,
                "carbon": 0,
                "greener": 0,
                "solutions": 0,
                "actions": 0,
                "goals": 0,
                "completed": 0,
            }

        ctk.CTkLabel(
            stats_frame,
            text="Quick Snapshot",
            font=("Segoe UI", 14, "bold"),
            text_color="#4a3f6e",
        ).grid(row=0, column=0, padx=18, pady=(18, 10), sticky="w")

        # Calculate total suggestions across all idea categories
        total_suggestions = (
            stats.get("renewable", 0)
            + stats.get("communities", 0)
            + stats.get("carbon", 0)
            + stats.get("greener", 0)
            + stats.get("solutions", 0)
        )

        ctk.CTkLabel(
            stats_frame,
            text=f"Total Suggestions: {total_suggestions}",
            font=("Segoe UI", 12),
            text_color="#4a3f6e",
        ).grid(row=1, column=0, padx=18, pady=4, sticky="w")

        ctk.CTkLabel(
            stats_frame,
            text=f"  • Renewable: {stats.get('renewable', 0)} | Communities: {stats.get('communities', 0)}",
            font=("Segoe UI", 11),
            text_color="#6a5f7e",
        ).grid(row=2, column=0, padx=18, pady=2, sticky="w")

        ctk.CTkLabel(
            stats_frame,
            text=f"  • Greener Planet: {stats.get('greener', 0)} | Solutions: {stats.get('solutions', 0)}",
            font=("Segoe UI", 11),
            text_color="#6a5f7e",
        ).grid(row=3, column=0, padx=18, pady=2, sticky="w")

        ctk.CTkLabel(
            stats_frame,
            text=(
                f"Action Plans: {stats.get('actions', 0)} | "
                f"Goals: {stats.get('goals', 0)} | "
                f"Completed: {stats.get('completed', 0)}"
            ),
            font=("Segoe UI", 12),
            text_color="#4a3f6e",
        ).grid(row=4, column=0, padx=18, pady=(8, 20), sticky="w")

        # Buttons to move to other management screens
        btn_frame = ctk.CTkFrame(main_card, fg_color="transparent")
        btn_frame.grid(row=2, column=0, sticky="ew", padx=24, pady=(0, 30))
        btn_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkButton(
            btn_frame,
            text="View Categories",
            font=("Segoe UI", 15, "bold"),
            fg_color="#1E88E5",
            hover_color="#1976D2",
            height=56,
            corner_radius=28,
            command=self.view_categories,
        ).grid(row=0, column=0, pady=10, sticky="ew")

        ctk.CTkButton(
            btn_frame,
            text="Update Entries",
            font=("Segoe UI", 15, "bold"),
            fg_color="#4CAF50",
            hover_color="#388E3C",
            height=56,
            corner_radius=28,
            command=self.update_entries,
        ).grid(row=1, column=0, pady=10, sticky="ew")

        ctk.CTkButton(
            btn_frame,
            text="Delete Entries",
            font=("Segoe UI", 15, "bold"),
            fg_color="#E53935",
            hover_color="#D32F2F",
            height=56,
            corner_radius=28,
            command=self.delete_entries,
        ).grid(row=2, column=0, pady=10, sticky="ew")

    def view_categories(self) -> None:
        """Open the categories screen showing idea types."""

        self.destroy()
        launch(CATEGORIES_SCRIPT, self.username)

    def update_entries(self) -> None:
        """Open the screen for editing existing user entries."""

        self.destroy()
        launch(UPDATE_SCRIPT, self.username)

    def delete_entries(self) -> None:
        """Open the screen for deleting user entries."""

        self.destroy()
        launch(DELETE_SCRIPT, self.username)

    def go_back(self) -> None:
        """Return to the dashboard window."""

        self.destroy()
        launch(DASHBOARD_SCRIPT, self.username)


if __name__ == "__main__":
    username_arg = sys.argv[1] if len(sys.argv) > 1 else "Guest"
    app = HomeApp(username_arg)
    app.mainloop()