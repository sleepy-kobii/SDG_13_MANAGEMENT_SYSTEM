"""Generic Add Idea window for user-generated climate actions."""

from __future__ import annotations

import os
import subprocess
import sys
from tkinter import messagebox
from typing import Callable, Dict

import customtkinter as ctk

from data_manager import (
    CATEGORY_BUCKETS,
    add_action_plan,
    add_category_idea,
    add_goal,
    add_renewable_idea,
)

APP_DIR = os.path.dirname(os.path.abspath(__file__))
RENEWABLE_SCRIPT = os.path.join(APP_DIR, "renewable_energy.py")
CARBON_SCRIPT = os.path.join(APP_DIR, "carbon_footprint.py")
GREENER_SCRIPT = os.path.join(APP_DIR, "greener_planet.py")
SOLUTIONS_SCRIPT = os.path.join(APP_DIR, "climate_solutions.py")
UPDATE_SCRIPT = os.path.join(APP_DIR, "update_content.py")
HOME_SCRIPT = os.path.join(APP_DIR, "home.py")

ctk.set_appearance_mode("light")


def launch(script: str, *args: str) -> None:
    if not os.path.exists(script):
        print(f"Warning: script not found -> {script}")
        return
    subprocess.Popen([sys.executable, script, *args], cwd=APP_DIR)


class AddIdeaApp(ctk.CTk):
    ROUTES: Dict[str, Dict[str, object]] = {
        "renewable": {
            "title": "Add Renewable Idea",
            "helper": lambda user, title, desc, target: add_renewable_idea(user, title, desc),
            "return_script": RENEWABLE_SCRIPT,
        },
        "carbon": {
            "title": "Add Carbon Footprint Idea",
            "helper": lambda user, title, desc, target: add_category_idea(
                user,
                CATEGORY_BUCKETS["carbon"],
                title,
                desc,
            ),
            "return_script": CARBON_SCRIPT,
        },
        "greener": {
            "title": "Add Greener Planet Idea",
            "helper": lambda user, title, desc, target: add_category_idea(
                user,
                CATEGORY_BUCKETS["greener"],
                title,
                desc,
            ),
            "return_script": GREENER_SCRIPT,
        },
        "solutions": {
            "title": "Add Climate Solution",
            "helper": lambda user, title, desc, target: add_category_idea(
                user,
                CATEGORY_BUCKETS["solutions"],
                title,
                desc,
            ),
            "return_script": SOLUTIONS_SCRIPT,
        },
        "actions": {
            "title": "Add Action Plan",
            "helper": lambda user, title, desc, target: add_action_plan(user, title, desc),
            "return_script": UPDATE_SCRIPT,
        },
        "goals": {
            "title": "Add Goal",
            "helper": lambda user, title, desc, target: add_goal(user, title, desc, target or None),
            "return_script": UPDATE_SCRIPT,
        },
    }

    def __init__(self, username: str, route_key: str) -> None:
        super().__init__()
        self.username = username
        self.route_key = route_key

        route = self.ROUTES.get(route_key)
        if route is None:
            messagebox.showerror("Unsupported", f"Unknown category '{route_key}'.")
            launch(HOME_SCRIPT, self.username)
            self.destroy()
            return

        self.route_config = route

        self.title(route["title"])  # type: ignore[arg-type]
        self.geometry("420x420+360+80")
        self.resizable(True, True)
        self.configure(fg_color="#f6f2ff")

        main_card = ctk.CTkFrame(self, width=360, height=360, corner_radius=20, fg_color="white", border_width=1, border_color="#e0d7ff")
        main_card.place(relx=0.5, rely=0.5, anchor="center")

        header = ctk.CTkFrame(main_card, fg_color="#7b2cbf", corner_radius=20, height=90)
        header.pack(fill="x")
        ctk.CTkLabel(header, text=route["title"], font=("Segoe UI", 18, "bold"), text_color="white").pack(pady=(20, 0))
        ctk.CTkLabel(header, text="Share your idea to keep climate action moving", font=("Segoe UI", 12), text_color="white").pack(pady=(4, 16))

        form = ctk.CTkFrame(main_card, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=24, pady=16)

        ctk.CTkLabel(form, text="Title", font=("Segoe UI", 12, "bold"), text_color="#3b2d63").pack(anchor="w")
        self.title_entry = ctk.CTkEntry(form, width=300, placeholder_text="Enter a concise headline")
        self.title_entry.pack(fill="x", pady=(4, 12))

        ctk.CTkLabel(form, text="Description", font=("Segoe UI", 12, "bold"), text_color="#3b2d63").pack(anchor="w")
        self.description_text = ctk.CTkTextbox(form, width=300, height=140)
        self.description_text.pack(fill="both", pady=(4, 12))

        ctk.CTkLabel(form, text="Target Date (optional)", font=("Segoe UI", 12, "bold"), text_color="#3b2d63").pack(anchor="w")
        self.target_entry = ctk.CTkEntry(form, width=300, placeholder_text="YYYY-MM-DD or leave blank")
        self.target_entry.pack(fill="x", pady=(4, 8))

        btn_frame = ctk.CTkFrame(main_card, fg_color="transparent")
        btn_frame.pack(pady=12)

        ctk.CTkButton(
            btn_frame,
            text="Save",
            font=("Segoe UI", 13, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=140,
            command=self.save_entry,
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            font=("Segoe UI", 13, "bold"),
            fg_color="#9e9e9e",
            hover_color="#757575",
            width=140,
            command=self.go_back,
        ).pack(side="left", padx=8)

    def save_entry(self) -> None:
        title_value = self.title_entry.get().strip()
        description_value = self.description_text.get("1.0", "end").strip()
        target_value = self.target_entry.get().strip()

        if not title_value or not description_value:
            messagebox.showerror("Missing Details", "Please provide both a title and description.")
            return

        helper: Callable[[str, str, str, str], object] = self.route_config["helper"]  # type: ignore[assignment]
        try:
            helper(self.username, title_value, description_value, target_value)
        except Exception as exc:
            messagebox.showerror("Error", f"Unable to save your idea.\n{exc}")
            return

        messagebox.showinfo("Saved", "Your entry has been saved.")
        self.go_back()

    def go_back(self) -> None:
        return_script = self.route_config.get("return_script")
        self.destroy()
        if isinstance(return_script, str) and return_script:
            launch(return_script, self.username)


def _bootstrap() -> None:
    if len(sys.argv) < 3:
        messagebox.showerror("Missing Context", "Username and category are required.")
        return
    username_arg = sys.argv[1]
    route_key = sys.argv[2]
    app = AddIdeaApp(username_arg, route_key)
    if app.winfo_exists():  # Avoid mainloop if init failed
        app.mainloop()


if __name__ == "__main__":
    _bootstrap()
