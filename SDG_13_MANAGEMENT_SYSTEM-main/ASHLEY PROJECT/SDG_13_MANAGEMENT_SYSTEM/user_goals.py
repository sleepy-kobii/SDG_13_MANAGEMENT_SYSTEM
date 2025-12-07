import os
import subprocess
import sys
from tkinter import messagebox

import customtkinter as ctk

from data_manager import add_goal, list_user_content, mark_goal_completed, delete_goal as delete_goal_record

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DASHBOARD_SCRIPT = os.path.join(APP_DIR, "dashboard.py")
COMPLETED_SCRIPT = os.path.join(APP_DIR, "completed.py")

ctk.set_appearance_mode("light")


def launch(script: str, *args: str) -> None:
    subprocess.Popen([sys.executable, script, *args], cwd=APP_DIR)


class GoalsApp(ctk.CTk):
    def __init__(self, username: str) -> None:
        super().__init__()
        self.username = username

        self.title("Climate Goals")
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
        ctk.CTkLabel(header, text="Goals", font=("Segoe UI", 22, "bold"), text_color="white").place(x=98, y=44)
        ctk.CTkLabel(header, text="Set targets and celebrate your milestones", font=("Segoe UI", 12), text_color="white").place(x=98, y=78)

        ctk.CTkButton(
            main_card,
            text="+ New Goal",
            font=("Segoe UI", 15, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=360,
            height=52,
            corner_radius=26,
            command=self.open_add_dialog,
        ).place(relx=0.5, y=180, anchor="center")

        self.list_frame = ctk.CTkScrollableFrame(main_card, width=400, height=420, corner_radius=18, fg_color="#e8f5ff")
        self.list_frame.place(relx=0.5, rely=0.63, anchor="center")

        ctk.CTkButton(
            main_card,
            text="View Completed",
            font=("Segoe UI", 13, "bold"),
            fg_color="#d1f2ff",
            text_color="#006064",
            hover_color="#b2ebf2",
            width=160,
            height=40,
            corner_radius=20,
            command=self.open_completed,
        ).place(relx=0.75, rely=0.92, anchor="center")

        self.populate_goals()

    def populate_goals(self) -> None:
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        content = list_user_content(self.username)
        goals = content.get("goals", [])
        if not goals:
            ctk.CTkLabel(self.list_frame, text="No goals yet. Create one to begin!", font=("Segoe UI", 13), text_color="#486d84").pack(pady=20)
            return

        for goal in goals:
            self._create_goal_card(goal)

    def _create_goal_card(self, goal: dict) -> None:
        card = ctk.CTkFrame(self.list_frame, fg_color="#ffffff", corner_radius=14)
        card.pack(fill="x", padx=16, pady=12)
        ctk.CTkLabel(card, text=goal.get("title", "Untitled"), font=("Segoe UI", 15, "bold"), text_color="#01579B").pack(anchor="w", padx=18, pady=(14, 6))
        ctk.CTkLabel(card, text=goal.get("description", ""), font=("Segoe UI", 12), text_color="#37474f", wraplength=320, justify="left").pack(anchor="w", padx=18, pady=(0, 8))
        target = goal.get("target_date")
        if target:
            ctk.CTkLabel(card, text=f"Target: {target}", font=("Segoe UI", 12, "bold"), text_color="#006064").pack(anchor="w", padx=18, pady=(0, 10))

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.pack(fill="x", padx=16, pady=(0, 14))
        ctk.CTkButton(
            button_row,
            text="Mark Completed",
            font=("Segoe UI", 12, "bold"),
            fg_color="#00ACC1",
            hover_color="#00838F",
            command=lambda gid=goal.get("id"): self.complete_goal(gid),
        ).pack(side="left")

        ctk.CTkButton(
            button_row,
            text="Delete",
            font=("Segoe UI", 12, "bold"),
            fg_color="#f44336",
            hover_color="#d32f2f",
            command=lambda gid=goal.get("id"): self.delete_goal_entry(gid),
        ).pack(side="left", padx=(12, 0))

    def open_add_dialog(self) -> None:
        dialog = ctk.CTkToplevel(self)
        dialog.title("New Goal")
        dialog.geometry("380x380+400+160")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Title", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(20, 6))
        title_entry = ctk.CTkEntry(dialog, width=320, placeholder_text="E.g. Host 5 climate education workshops")
        title_entry.pack(padx=20)

        ctk.CTkLabel(dialog, text="Description", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(16, 6))
        description_text = ctk.CTkTextbox(dialog, width=320, height=150)
        description_text.pack(padx=20)

        ctk.CTkLabel(dialog, text="Target Date (optional)", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(16, 6))
        date_entry = ctk.CTkEntry(dialog, width=320, placeholder_text="YYYY-MM-DD or similar")
        date_entry.pack(padx=20)

        def submit() -> None:
            title = title_entry.get().strip()
            description = description_text.get("1.0", "end").strip()
            target = date_entry.get().strip()
            if not title or not description:
                messagebox.showerror("Missing Details", "Please provide both a title and description.")
                return
            try:
                add_goal(self.username, title, description, target_date=target)
            except Exception as exc:
                messagebox.showerror("Error", f"Unable to save the goal.\n{exc}")
                return
            messagebox.showinfo("Saved", "Goal created!")
            dialog.destroy()
            self.populate_goals()

        # Buttons: Save and Cancel
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=18)

        ctk.CTkButton(btn_frame, text="Save", fg_color="#7b2cbf", hover_color="#6a1b9a", command=submit, width=140, height=36).pack(side="left", padx=8)
        ctk.CTkButton(btn_frame, text="Cancel", fg_color="#9e9e9e", hover_color="#757575", command=dialog.destroy, width=140, height=36).pack(side="left", padx=8)

    def complete_goal(self, goal_id: str) -> None:
        if not goal_id:
            return
        if not messagebox.askyesno("Complete Goal", "Mark this goal as completed?"):
            return
        if mark_goal_completed(self.username, goal_id):
            messagebox.showinfo("Well done!", "The goal is now in Completed.")
            self.populate_goals()
        else:
            messagebox.showerror("Not Found", "Could not complete this goal. Please refresh.")

    def go_back(self) -> None:
        self.destroy()
        launch(DASHBOARD_SCRIPT, self.username)

    def open_completed(self) -> None:
        self.destroy()
        launch(COMPLETED_SCRIPT, self.username)


if __name__ == "__main__":
    username = sys.argv[1] if len(sys.argv) > 1 else "Guest"

    def delete_goal_entry(self, goal_id: str) -> None:
        if not goal_id:
            return
        if not messagebox.askyesno("Delete Goal", "Remove this goal permanently?"):
            return
        if delete_goal_record(self.username, goal_id):
            messagebox.showinfo("Deleted", "Goal removed.")
            self.populate_goals()
        else:
            messagebox.showerror("Not Found", "Goal could not be removed. Please refresh.")
    app = GoalsApp(username)
    app.mainloop()
