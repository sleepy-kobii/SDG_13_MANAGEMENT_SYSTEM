import os
import subprocess
import sys
from tkinter import messagebox

import customtkinter as ctk

from data_manager import add_action_plan, list_user_content, mark_action_completed, get_user_profile

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DASHBOARD_SCRIPT = os.path.join(APP_DIR, "dashboard.py")
COMPLETED_SCRIPT = os.path.join(APP_DIR, "completed.py")

ctk.set_appearance_mode("light")

def launch(script: str, *args: str) -> None:
    subprocess.Popen([sys.executable, script, *args], cwd=APP_DIR)

class ActionPlansApp(ctk.CTk):
    def __init__(self, username: str) -> None:
        super().__init__()
        self.username = username

        self.title("Action Plans")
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
        ctk.CTkLabel(header, text="Action Plans", font=("Segoe UI", 22, "bold"), text_color="white").place(x=98, y=44)
        ctk.CTkLabel(header, text="Organise and track your climate initiatives", font=("Segoe UI", 12), text_color="white").place(x=98, y=78)

        ctk.CTkButton(
            main_card,
            text="+ New Plan",
            font=("Segoe UI", 15, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=360,
            height=52,
            corner_radius=26,
            command=self.open_add_dialog,
        ).place(relx=0.5, y=180, anchor="center")

        self.list_frame = ctk.CTkScrollableFrame(main_card, width=400, height=420, corner_radius=18, fg_color="#f4f1ff")
        self.list_frame.place(relx=0.5, rely=0.63, anchor="center")

        ctk.CTkButton(
            main_card,
            text="View Completed",
            font=("Segoe UI", 13, "bold"),
            fg_color="#ede7ff",
            text_color="#4527a0",
            hover_color="#d1c4e9",
            width=160,
            height=40,
            corner_radius=20,
            command=self.open_completed,
        ).place(relx=0.75, rely=0.92, anchor="center")

        self.populate_plans()

    def populate_plans(self) -> None:
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        content = list_user_content(self.username)
        plans = content.get("actions", [])
        if not plans:
            ctk.CTkLabel(self.list_frame, text="No action plans yet. Add one to get started!", font=("Segoe UI", 13), text_color="#5a6170").pack(pady=20)
            return

        for plan in plans:
            self._create_plan_card(plan)

    def _create_plan_card(self, plan: dict) -> None:
        card = ctk.CTkFrame(self.list_frame, fg_color="#ffffff", corner_radius=14)
        card.pack(fill="x", padx=16, pady=12)
        ctk.CTkLabel(card, text=plan.get("title", "Untitled"), font=("Segoe UI", 15, "bold"), text_color="#4527a0").pack(anchor="w", padx=18, pady=(14, 6))
        ctk.CTkLabel(card, text=plan.get("description", ""), font=("Segoe UI", 12), text_color="#37474f", wraplength=320, justify="left").pack(anchor="w", padx=18, pady=(0, 10))

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.pack(fill="x", padx=16, pady=(0, 14))
        ctk.CTkButton(
            button_row,
            text="Mark Completed",
            font=("Segoe UI", 12, "bold"),
            fg_color="#4CAF50",
            hover_color="#388E3C",
            command=lambda pid=plan.get("id"): self.complete_plan(pid),
        ).pack(side="left")

    def open_add_dialog(self) -> None:
        dialog = ctk.CTkToplevel(self)
        dialog.title("New Action Plan")
        dialog.geometry("380x340+400+160")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Title", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(20, 6))
        title_entry = ctk.CTkEntry(dialog, width=320, placeholder_text="E.g. Launch zero-waste drive")
        title_entry.pack(padx=20)

        ctk.CTkLabel(dialog, text="Description", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(16, 6))
        description_text = ctk.CTkTextbox(dialog, width=320, height=150)
        description_text.pack(padx=20)

        def submit() -> None:
            title = title_entry.get().strip()
            description = description_text.get("1.0", "end").strip()
            if not title or not description:
                messagebox.showerror("Missing Details", "Please provide both a title and description.")
                return
            try:
                # FIXED: Function name is add_action_plan (no 's')
                add_action_plan(self.username, title, description)
                messagebox.showinfo("Saved", "Action plan created!")
                dialog.destroy()
                self.populate_plans()
            except ValueError as e:
                messagebox.showerror("User Error", f"User not found: {e}")
                return
            except Exception as exc:
                messagebox.showerror("Error", f"Unable to save the action plan.\n{exc}")
                return

        # Buttons: Save and Cancel
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=18)

        ctk.CTkButton(btn_frame, text="Save", fg_color="#7b2cbf", hover_color="#6a1b9a", command=submit, width=140, height=36).pack(side="left", padx=8)
        ctk.CTkButton(btn_frame, text="Cancel", fg_color="#9e9e9e", hover_color="#757575", command=dialog.destroy, width=140, height=36).pack(side="left", padx=8)

    def complete_plan(self, plan_id: str) -> None:
        if not plan_id:
            return
        if not messagebox.askyesno("Complete Plan", "Mark this action plan as completed?"):
            return
        if mark_action_completed(self.username, plan_id):
            messagebox.showinfo("Great work!", "The plan is now listed under Completed.")
            self.populate_plans()
        else:
            messagebox.showerror("Not Found", "Could not complete this plan. Please refresh.")

    def go_back(self) -> None:
        self.destroy()
        launch(DASHBOARD_SCRIPT, self.username)

    def open_completed(self) -> None:
        self.destroy()
        launch(COMPLETED_SCRIPT, self.username)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        messagebox.showerror("Error", "No username provided!")
        exit(1)
    
    username = sys.argv[1]
    
    # Validate user exists
    user_profile = get_user_profile(username)
    if not user_profile:
        messagebox.showerror("Error", f"User '{username}' not found. Please sign up first.")
        exit(1)
    
    app = ActionPlansApp(username)
    app.mainloop()