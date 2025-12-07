import os
import subprocess
import sys
from tkinter import messagebox

import customtkinter as ctk

from data_manager import list_user_content

APP_DIR = os.path.dirname(os.path.abspath(__file__))
CATEGORIES_SCRIPT = os.path.join(APP_DIR, "categories.py")

ctk.set_appearance_mode("light")


def launch(script: str, *args: str) -> None:
    if not os.path.exists(script):
        print(f"Warning: script not found -> {script}")
        return
    subprocess.Popen([sys.executable, script, *args], cwd=APP_DIR)


class GreenerPlanetApp(ctk.CTk):
    ACTIONS = [
        ("Use Sustainable Transportation", "transportation"),
        ("Support Green Infrastructure", "infrastructure"),
        ("Practice Water Conservation", "water")
    ]

    def __init__(self, username: str) -> None:
        super().__init__()
        self.username = username

        self.title("Building a Greener, Safer Planet")
        self.geometry("480x780")
        self.resizable(True, True)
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
            header,
            text="←",
            font=("Segoe UI", 18, "bold"),
            fg_color="transparent",
            hover_color="#6a1b9a",
            width=44,
            height=44,
            command=self.go_back,
        ).place(x=22, y=32)

        # centered header text
        title = ctk.CTkLabel(
            header,
            text="Building a Greener, Safer Planet",
            font=("Segoe UI", 19, "bold"),
            text_color="white",
            wraplength=320,  # Fixed text cutoff
            justify="center"
        )
        title.place(relx=0.5, y=36, anchor="n")

        subtitle = ctk.CTkLabel(
            header,
            text="Core sustainability actions that stay put",
            font=("Segoe UI", 13),
            text_color="white"
        )
        subtitle.place(relx=0.5, y=86, anchor="n")

        # ---------------- LIST ----------------
        list_frame = ctk.CTkScrollableFrame(
            main_card, fg_color="#f1fff8",
            corner_radius=18
        )
        list_frame.grid(row=1, column=0, padx=20, pady=(20, 10), sticky="nsew")

        for title, action_type in self.ACTIONS:
            self._add_action_section(list_frame, title, action_type)

    def _add_action_section(self, parent, title: str, action_type: str):
        # Action header (Fixed actions)
        header_frame = ctk.CTkFrame(parent, fg_color="#E8F5E9", corner_radius=12)
        header_frame.pack(fill="x", padx=12, pady=(8, 4))
        
        ctk.CTkLabel(
            header_frame, 
            text=title, 
            font=("Segoe UI", 15, "bold"), 
            text_color="#1B5E20"
        ).pack(side="left", padx=16, pady=12)
        
        ctk.CTkLabel(
            header_frame, 
            text="Fixed", 
            fg_color="#388E3C", 
            text_color="white",
            font=("Segoe UI", 12, "bold"),
            corner_radius=8, 
            width=70
        ).pack(side="right", padx=16, pady=12)

        # User suggestions container
        suggestions_container = ctk.CTkFrame(parent, fg_color="white", corner_radius=12)
        suggestions_container.pack(fill="x", padx=12, pady=(0, 8))

        ctk.CTkLabel(
            suggestions_container,
            text="Your Suggestions",
            font=("Segoe UI", 14, "bold"),
            text_color="#1a237e",
        ).pack(anchor="w", padx=16, pady=(12, 4))

        suggestions_frame = ctk.CTkFrame(suggestions_container, fg_color="transparent")
        suggestions_frame.pack(fill="x", padx=12, pady=(0, 12))

        # Load and display user suggestions for this action
        self._load_suggestions(suggestions_frame, action_type)

        # + Add button for this action
        add_btn = ctk.CTkButton(
            parent,
            text="+ Add",
            font=("Segoe UI", 15, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=320,
            height=52,
            corner_radius=26,
            command=lambda at=action_type: self.open_add_window(at)
        )
        add_btn.pack(pady=(0, 16))

    def _load_suggestions(self, parent, action_type: str):
        """Load and display user suggestions for the given action"""
        for widget in parent.winfo_children():
            widget.destroy()

        try:
            content = list_user_content(self.username)
            bucket = "greener_planet"  # Using greener_planet bucket
            items = content.get(bucket, [])
            
            # Filter items by action_type (stored in 'type' field)
            filtered_items = [item for item in items if item.get('type') == action_type]
            
            if not filtered_items:
                ctk.CTkLabel(
                    parent,
                    text="No custom suggestions yet. Use + Add to contribute.",
                    font=("Segoe UI", 12),
                    text_color="#546e7a"
                ).pack(pady=6)
                return

            for item in filtered_items:
                frame = ctk.CTkFrame(parent, fg_color="#eef4ff", corner_radius=10)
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

        except Exception as exc:
            messagebox.showerror("Error", f"Unable to load suggestions.\n{exc}")

    def open_add_window(self, action_type: str):
        """Open modal dialog to add new suggestion for the specified action"""
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Add {self._get_action_name(action_type)} Idea")
        dialog.geometry("380x420+400+160")
        dialog.transient(self)
        dialog.grab_set()

        # Header
        header_color = "#7b2cbf"
        header = ctk.CTkFrame(dialog, height=80, fg_color=header_color, corner_radius=24)
        header.place(x=0, y=0)
        ctk.CTkLabel(
            header, 
            text=f"Add {self._get_action_name(action_type)} Idea", 
            font=("Segoe UI", 20, "bold"), 
            text_color="white"
        ).place(relx=0.5, rely=0.3, anchor="center")
        ctk.CTkLabel(
            header, 
            text="Share your idea for a greener planet", 
            font=("Segoe UI", 12), 
            text_color="white"
        ).place(relx=0.5, rely=0.7, anchor="center")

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
            command=lambda: self.submit_idea(title_entry, description_text, date_entry, dialog, action_type)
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

    def _get_action_name(self, action_type: str) -> str:
        """Get human-readable name for action type"""
        names = {
            "transportation": "Sustainable Transportation",
            "infrastructure": "Green Infrastructure", 
            "water": "Water Conservation"
        }
        return names.get(action_type, action_type.replace("_", " ").title())

    def submit_idea(self, title_entry, description_text, date_entry, dialog, action_type: str):
        """Handle idea submission"""
        from data_manager import add_category_idea  # Import here to avoid circular import
        
        title = title_entry.get().strip()
        description = description_text.get("1.0", "end").strip()
        target_date = date_entry.get().strip() if date_entry.get().strip() else None

        if not title or not description:
            messagebox.showerror("Missing Details", "Please provide both a title and description.")
            return

        try:
            # Add the action_type as the 'type' field
            add_category_idea(self.username, "greener_planet", title, description, contact="", type=action_type)
            messagebox.showinfo("Saved", f"{self._get_action_name(action_type)} idea added!")
            dialog.destroy()
            self.refresh_all_sections()
        except ValueError as e:
            messagebox.showerror("User Error", f"User not found: {e}")
            return
        except Exception as exc:
            messagebox.showerror("Error", f"Unable to save the idea.\n{exc}")
            return

    def refresh_all_sections(self):
        """Refresh all suggestion sections"""
        self.destroy()
        app = GreenerPlanetApp(self.username)
        app.mainloop()

    def go_back(self) -> None:
        self.destroy()
        launch(CATEGORIES_SCRIPT, self.username)


if __name__ == "__main__":
    username = sys.argv[1] if len(sys.argv) > 1 else "Guest"
    app = GreenerPlanetApp(username)
    app.mainloop()