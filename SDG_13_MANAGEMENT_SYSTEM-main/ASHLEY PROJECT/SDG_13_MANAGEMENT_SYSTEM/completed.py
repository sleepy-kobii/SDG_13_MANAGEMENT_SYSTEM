import os
import subprocess
import sys
from datetime import datetime

import customtkinter as ctk

from data_manager import list_user_content

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DASHBOARD_SCRIPT = os.path.join(APP_DIR, "dashboard.py")

ctk.set_appearance_mode("light")


def launch(script: str, *args: str) -> None:
    subprocess.Popen([sys.executable, script, *args], cwd=APP_DIR)


def format_timestamp(value: str) -> str:
    try:
        return datetime.fromisoformat(value).strftime("%b %d, %Y %H:%M")
    except Exception:
        return value or "--"


class CompletedApp(ctk.CTk):
    def __init__(self, username: str) -> None:
        super().__init__()
        self.username = username

        self.title("Completed Actions & Goals")
        self.geometry("520x760+320+20")
        self.resizable(True, True)

        main_card = ctk.CTkFrame(self, width=460, height=700, corner_radius=24, fg_color="white")
        main_card.place(relx=0.5, rely=0.5, anchor="center")

        header = ctk.CTkFrame(main_card, width=460, height=140, fg_color="#7b2cbf", corner_radius=24)
        header.place(x=0, y=0)
        ctk.CTkButton(
            header,
            text="←",
            font=("Segoe UI", 18, "bold"),
            fg_color="transparent",
            hover_color="#6a1b9a",
            width=44,
            height=44,
            command=self.go_back,
        ).place(x=24, y=36)
        ctk.CTkLabel(header, text="Completed", font=("Segoe UI", 22, "bold"), text_color="white").place(x=98, y=44)
        ctk.CTkLabel(header, text="Celebrate your climate wins", font=("Segoe UI", 12), text_color="white").place(x=98, y=78)

        self.list_frame = ctk.CTkScrollableFrame(main_card, width=400, height=500, corner_radius=18, fg_color="#f1f8ff")
        self.list_frame.place(relx=0.5, rely=0.58, anchor="center")

        ctk.CTkLabel(main_card, text="Completed items move here automatically from Actions and Goals", font=("Segoe UI", 11), text_color="#5a6170").place(relx=0.5, rely=0.9, anchor="center")

        self.populate_completed()

    def populate_completed(self) -> None:
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        content = list_user_content(self.username)
        completed = content.get("completed", [])
        if not completed:
            ctk.CTkLabel(self.list_frame, text="No completed items yet. Keep going!", font=("Segoe UI", 13), text_color="#486d84").pack(pady=24)
            return

        for item in completed:
            self._create_completed_card(item)

    def _create_completed_card(self, item: dict) -> None:
        card = ctk.CTkFrame(self.list_frame, fg_color="#ffffff", corner_radius=14)
        card.pack(fill="x", padx=16, pady=12)

        source = item.get("source", "")
        badge_text = "Action Plan" if source == "actions" else "Goal" if source == "goals" else source.title() or "Item"
        badge_color = "#4CAF50" if source == "actions" else "#00ACC1"

        header_row = ctk.CTkFrame(card, fg_color="transparent")
        header_row.pack(fill="x", padx=18, pady=(14, 6))
        ctk.CTkLabel(header_row, text=item.get("title", "Untitled"), font=("Segoe UI", 15, "bold"), text_color="#283593").pack(side="left")
        ctk.CTkLabel(header_row, text=badge_text, font=("Segoe UI", 12, "bold"), text_color="white", fg_color=badge_color, corner_radius=8, width=90).pack(side="right")

        body_text = item.get("description", "")
        if body_text:
            ctk.CTkLabel(card, text=body_text, font=("Segoe UI", 12), text_color="#37474f", wraplength=320, justify="left").pack(anchor="w", padx=18, pady=(0, 8))

        completed_on = format_timestamp(item.get("completed_on", ""))
        ctk.CTkLabel(card, text=f"Completed on: {completed_on}", font=("Segoe UI", 11, "bold"), text_color="#546e7a").pack(anchor="w", padx=18, pady=(0, 12))

    def go_back(self) -> None:
        self.destroy()
        launch(DASHBOARD_SCRIPT, self.username)


if __name__ == "__main__":
    username = sys.argv[1] if len(sys.argv) > 1 else "Guest"
    app = CompletedApp(username)
    app.mainloop()
