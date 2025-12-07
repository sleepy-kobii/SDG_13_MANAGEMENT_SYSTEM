import os
import subprocess
import sys
from tkinter import messagebox

import customtkinter as ctk

from data_manager import list_user_content, add_category_idea

APP_DIR = os.path.dirname(os.path.abspath(__file__))
CARBON_SCRIPT = os.path.join(APP_DIR, "carbon_footprint.py")
ADD_IDEA_SCRIPT = os.path.join(APP_DIR, "add_idea.py")

ctk.set_appearance_mode("light")


def launch(script: str, *args: str) -> None:
    if os.path.exists(script):
        subprocess.Popen([sys.executable, script, *args], cwd=APP_DIR)


class EnergyEfficiencyApp(ctk.CTk):
    def __init__(self, username: str):
        super().__init__()
        self.username = username

        self.title("Enhance Energy Efficiency")
        self.geometry("480x780")
        self.configure(fg_color="#e8f0ff")
        self.minsize(420, 680)

        # --- GRID FOR RESPONSIVENESS ---
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        main_card = ctk.CTkFrame(self, corner_radius=24, fg_color="white")
        main_card.grid(row=0, column=0, padx=16, pady=16, sticky="nsew")
        main_card.grid_rowconfigure(1, weight=1)
        main_card.grid_columnconfigure(0, weight=1)

        # ---------------- HEADER ----------------
        header = ctk.CTkFrame(main_card, height=140, fg_color="#7b2cbf", corner_radius=24)
        header.grid(row=0, column=0, sticky="nsew")
        header.grid_propagate(False)

        # back button
        ctk.CTkButton(
            header, text="←", fg_color="transparent", hover_color="#6a1b9a",
            width=46, height=46, font=("Segoe UI", 22, "bold"),
            command=self.go_back
        ).place(x=18, y=32)

        # centered header text
        title = ctk.CTkLabel(
            header,
            text="Enhance Energy Efficiency",
            font=("Segoe UI", 22, "bold"),
            text_color="white"
        )
        title.place(relx=0.5, y=42, anchor="n")

        subtitle = ctk.CTkLabel(
            header,
            text="Practical ways to reduce energy consumption",
            font=("Segoe UI", 13),
            text_color="white"
        )
        subtitle.place(relx=0.5, y=82, anchor="n")

        # ---------------- LIST CONTENT ----------------
        list_frame = ctk.CTkScrollableFrame(
            main_card, corner_radius=18, fg_color="#f7faff"
        )
        list_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(20, 10))

        # Fixed actions (none for this category, but you can add them)
        # For now, just show user suggestions

        # user suggestions container
        self.custom_container = ctk.CTkFrame(list_frame, fg_color="white", corner_radius=12)
        self.custom_container.pack(fill="x", padx=12, pady=(16, 0))

        ctk.CTkLabel(
            self.custom_container,
            text="Your Suggestions",
            font=("Segoe UI", 15, "bold"),
            text_color="#1a237e",
        ).pack(anchor="w", padx=16, pady=(12, 4))

        self.suggestions_frame = ctk.CTkFrame(self.custom_container, fg_color="transparent")
        self.suggestions_frame.pack(fill="x", padx=12, pady=(0, 12))

        # ---------------- ADD BUTTON ----------------
        action_row = ctk.CTkFrame(main_card, fg_color="transparent")
        action_row.grid(row=2, column=0, pady=(5, 22))

        ctk.CTkButton(
            action_row,
            text="+ Add",
            font=("Segoe UI", 16, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=340,
            height=54,
            corner_radius=28,
            command=self.open_add_window,
        ).pack()

        self.refresh_suggestions()

    # ------------------------------------------------------

    def refresh_suggestions(self):
        for widget in self.suggestions_frame.winfo_children():
            widget.destroy()

        try:
            content = list_user_content(self.username)
        except Exception as exc:
            messagebox.showerror("Error", f"Unable to load your ideas.\n{exc}")
            return

        items = content.get("carbon_ideas", [])  # Change bucket as needed
        if not items:
            ctk.CTkLabel(
                self.suggestions_frame,
                text="No custom suggestions yet. Use + Add to contribute.",
                font=("Segoe UI", 12),
                text_color="#546e7a"
            ).pack(pady=6)
            return

        for item in items:
            frame = ctk.CTkFrame(self.suggestions_frame, fg_color="#eef4ff", corner_radius=10)
            frame.pack(fill="x", padx=6, pady=8)

            ctk.CTkLabel(
                frame,
                text=item.get("title", "Untitled"),
                font=("Segoe UI", 13, "bold"),
                text_color="#1a237e"
            ).pack(anchor="w", padx=12, pady=(10, 4))

            ctk.CTkLabel(
                frame,
                text=item.get("description", ""),
                font=("Segoe UI", 12),
                text_color="#37474f",
                wraplength=300,
                justify="left"
            ).pack(anchor="w", padx=12, pady=(0, 10))

    # ------------------------------------------------------

    def open_add_window(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Add Energy Efficiency Idea")
        dialog.geometry("380x420+400+160")
        dialog.transient(self)
        dialog.grab_set()

        # Header
        header = ctk.CTkFrame(dialog, height=80, fg_color="#7b2cbf", corner_radius=24)
        header.place(x=0, y=0)
        ctk.CTkLabel(header, text="Add Energy Efficiency Idea", font=("Segoe UI", 20, "bold"), text_color="white").place(relx=0.5, rely=0.3, anchor="center")
        ctk.CTkLabel(header, text="Share your idea to reduce energy waste", font=("Segoe UI", 12), text_color="white").place(relx=0.5, rely=0.7, anchor="center")

        # Form
        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(form_frame, text="Title", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(20, 6))
        title_entry = ctk.CTkEntry(form_frame, width=320, placeholder_text="Enter a concise headline")
        title_entry.pack(padx=20)

        ctk.CTkLabel(form_frame, text="Description", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(16, 6))
        description_text = ctk.CTkTextbox(form_frame, width=320, height=150)
        description_text.pack(padx=20)

        ctk.CTkLabel(form_frame, text="Target Date (optional)", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(16, 6))
        date_entry = ctk.CTkEntry(form_frame, width=320, placeholder_text="YYYY-MM-DD or leave blank")
        date_entry.pack(padx=20)

        # Button container
        button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        button_frame.pack(pady=20)

        # Save button
        save_btn = ctk.CTkButton(
            button_frame,
            text="Save",
            font=("Segoe UI", 13, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=120,
            height=35,
            command=lambda: self.submit_idea(title_entry, description_text, date_entry, dialog)
        )
        save_btn.pack(side="left", padx=8)

        # Cancel button
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            font=("Segoe UI", 13, "bold"),
            fg_color="#9e9e9e",
            hover_color="#757575",
            width=120,
            height=35,
            command=dialog.destroy
        )
        cancel_btn.pack(side="left", padx=8)

    def submit_idea(self, title_entry, description_text, date_entry, dialog):
        """Handle idea submission"""
        title = title_entry.get().strip()
        description = description_text.get("1.0", "end").strip()
        target_date = date_entry.get().strip() if date_entry.get().strip() else None

        if not title or not description:
            messagebox.showerror("Missing Details", "Please provide both a title and description.")
            return

        try:
            # Use carbon_ideas bucket for energy efficiency
            add_category_idea(self.username, "carbon_ideas", title, description)
            messagebox.showinfo("Saved", "Energy efficiency idea added!")
            dialog.destroy()
            self.refresh_suggestions()
        except ValueError as e:
            messagebox.showerror("User Error", f"User not found: {e}")
            return
        except Exception as exc:
            messagebox.showerror("Error", f"Unable to save the idea.\n{exc}")
            return

    def go_back(self):
        self.destroy()
        launch(CARBON_SCRIPT, self.username)


if __name__ == "__main__":
    username = sys.argv[1] if len(sys.argv) > 1 else "Guest"
    EnergyEfficiencyApp(username).mainloop()