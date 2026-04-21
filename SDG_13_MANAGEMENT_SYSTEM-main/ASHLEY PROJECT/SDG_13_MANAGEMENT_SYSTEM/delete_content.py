

"""Screen for deleting user-created entries in the SDG 13 app.

This window lets a logged-in user review all their saved content
(ideas, goals, action plans, completed items, etc.) and permanently
delete selected records from the database.
"""

from __future__ import annotations

import os
import subprocess
import sys
from tkinter import messagebox
from typing import List, Tuple

import customtkinter as ctk

from data_manager import (
    BUCKET_ACTIONS,
    BUCKET_CARBON,
    BUCKET_COMMUNITIES,
    BUCKET_GOALS,
    BUCKET_GREENER,
    BUCKET_RENEWABLE,
    BUCKET_SOLUTIONS,
    BUCKET_COMPLETED,
    delete_items,
    list_user_content,
)

# Base directory and script path used for navigation
APP_DIR = os.path.dirname(os.path.abspath(__file__))
HOME_SCRIPT = os.path.join(APP_DIR, "home.py")

ctk.set_appearance_mode("light")

# Human‑friendly labels for each content bucket
BUCKET_LABELS = {
    BUCKET_RENEWABLE: "Renewable Ideas",
    BUCKET_COMMUNITIES: "Community Groups",
    BUCKET_CARBON: "Carbon Footprint Ideas",
    BUCKET_GREENER: "Greener Planet Ideas",
    BUCKET_SOLUTIONS: "Climate Solutions",
    BUCKET_ACTIONS: "Action Plans",
    BUCKET_GOALS: "Goals",
    BUCKET_COMPLETED: "Completed Items",
}


def launch(script: str, *args: str) -> None:
    """Open another Python script in this project (new window)."""

    if not os.path.exists(script):
        print(f"Warning: script not found -> {script}")
        return
    subprocess.Popen([sys.executable, script, *args], cwd=APP_DIR)


class DeleteContentApp(ctk.CTk):
    """Main window for selecting and deleting user entries."""

    def __init__(self, username: str) -> None:
        """Build the delete screen layout and load the user's content."""

        super().__init__()
        self.username = username
        # List of (checkbox_var, bucket_name, item_id) for all rows
        self.selection_refs: List[Tuple[ctk.BooleanVar, str, str]] = []

        # Root window styling
        self.title("Delete Entries")
        self.geometry("520x760+320+20")
        self.resizable(True, True)
        self.configure(fg_color="#f5f2ff")

        # Fetch all deletable content for this user
        self.content = list_user_content(username)

        # Card container for the header, list and button
        main_card = ctk.CTkFrame(self, width=460, height=700, corner_radius=24, fg_color="white")
        main_card.place(relx=0.5, rely=0.5, anchor="center")

        # Top header section with title and back button
        header = ctk.CTkFrame(main_card, width=460, height=140, fg_color="#7b2cbf", corner_radius=24)
        header.place(x=0, y=0)
        ctk.CTkButton(
            header,
            text="\u2190",
            font=("Segoe UI", 18, "bold"),
            fg_color="transparent",
            hover_color="#6a1b9a",
            width=44,
            height=44,
            command=self.go_back,
        ).place(x=24, y=36)
        ctk.CTkLabel(header, text="Delete Entries", font=("Segoe UI", 22, "bold"), text_color="white").place(x=108, y=44)
        ctk.CTkLabel(
            header,
            text="Select items to remove from your hub",
            font=("Segoe UI", 12),
            text_color="white",
        ).place(x=108, y=78)

        # Scrollable list where each bucket and item row is rendered
        self.list_frame = ctk.CTkScrollableFrame(
            main_card,
            width=420,
            height=460,
            corner_radius=18,
            fg_color="#f7f3ff",
        )
        self.list_frame.place(relx=0.5, rely=0.58, anchor="center")

        # Red button that triggers deletion of all checked rows
        ctk.CTkButton(
            main_card,
            text="Delete Selected",
            font=("Segoe UI", 15, "bold"),
            fg_color="#E53935",
            hover_color="#D32F2F",
            width=360,
            height=52,
            corner_radius=26,
            command=self.delete_selected,
        ).place(relx=0.5, rely=0.9, anchor="center")

        # Initially populate the list with the current content
        self.populate_items()

    def go_back(self) -> None:
        """Return to the home hub screen."""

        self.destroy()
        launch(HOME_SCRIPT, self.username)

    def populate_items(self) -> None:
        """Render all user items grouped by bucket into the scroll area."""

        # Clear old widgets and checkbox references
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        self.selection_refs.clear()

        empty_state = True
        for bucket, label in BUCKET_LABELS.items():
            items = self.content.get(bucket, [])
            if not items:
                continue
            empty_state = False

            # A section per bucket
            section = ctk.CTkFrame(self.list_frame, fg_color="#ffffff", corner_radius=16)
            section.pack(fill="x", pady=12, padx=12)

            ctk.CTkLabel(
                section,
                text=label,
                font=("Segoe UI", 14, "bold"),
                text_color="#4a2b74",
            ).pack(anchor="w", padx=16, pady=(14, 0))

            # Each stored item becomes a row with a checkbox
            for item in items:
                row = ctk.CTkFrame(section, fg_color="#f2ecff", corner_radius=12)
                row.pack(fill="x", padx=16, pady=8)

                # Prefer title, then name, with a safe fallback
                title = item.get("title") or item.get("name") or "Untitled"

                # Build a compact subtitle using optional metadata
                subtitle_segments = []
                if item.get("contact"):
                    subtitle_segments.append(f"Contact: {item['contact']}")
                if item.get("target_date"):
                    subtitle_segments.append(f"Target: {item['target_date']}")
                if item.get("source"):
                    readable_source = str(item["source"]).replace("_", " ").title()
                    subtitle_segments.append(f"From: {readable_source}")
                if item.get("completed_at"):
                    subtitle_segments.append(f"Completed: {item['completed_at']}")
                subtitle = " | ".join(subtitle_segments)

                # Checkbox bound to a BooleanVar so we know what to delete
                var = ctk.BooleanVar(value=False)
                ctk.CTkCheckBox(
                    row,
                    text="",
                    variable=var,
                    fg_color="#7b2cbf",
                    hover_color="#6a1b9a",
                ).pack(side="left", padx=(12, 6), pady=12)

                # Text block with title, optional subtitle and description
                text_block = ctk.CTkFrame(row, fg_color="transparent")
                text_block.pack(side="left", fill="both", expand=True)
                ctk.CTkLabel(
                    text_block,
                    text=title,
                    font=("Segoe UI", 13, "bold"),
                    text_color="#3b2d63",
                ).pack(anchor="w")
                if subtitle:
                    ctk.CTkLabel(
                        text_block,
                        text=subtitle,
                        font=("Segoe UI", 11),
                        text_color="#5a6170",
                    ).pack(anchor="w", pady=(0, 4))
                if item.get("description"):
                    ctk.CTkLabel(
                        text_block,
                        text=item["description"],
                        font=("Segoe UI", 11),
                        text_color="#424b57",
                        wraplength=240,
                        justify="left",
                    ).pack(anchor="w", pady=(0, 6))

                # Store reference so delete_selected knows what to remove
                self.selection_refs.append((var, bucket, item.get("id", "")))

        if empty_state:
            # Simple message when user has no custom entries yet
            ctk.CTkLabel(
                self.list_frame,
                text="No custom entries yet. Add ideas to manage deletions here.",
                font=("Segoe UI", 12),
                text_color="#5a6170",
            ).pack(pady=24)

    def delete_selected(self) -> None:
        """Delete all items whose checkboxes are checked."""

        targets: List[Tuple[str, str]] = []
        for var, bucket, item_id in self.selection_refs:
            if var.get() and item_id:
                targets.append((bucket, item_id))

        if not targets:
            messagebox.showwarning("Nothing Selected", "Choose at least one item to delete.")
            return

        # Ask the user to confirm this irreversible operation
        confirm = messagebox.askyesno(
            "Confirm Deletion",
            "This will permanently remove the selected items. Continue?",
        )
        if not confirm:
            return

        removed = delete_items(self.username, targets)
        if removed <= 0:
            messagebox.showerror("Deletion Failed", "No items were removed. Please try again.")
            return

        messagebox.showinfo("Deleted", f"Removed {removed} item(s).")

        # Refresh local snapshot and re-render the UI
        self.content = list_user_content(self.username)
        self.populate_items()


if __name__ == "__main__":
    # Allow direct execution of this screen, defaulting to a Guest user.
    username = sys.argv[1] if len(sys.argv) > 1 else "Guest"
    app = DeleteContentApp(username)
    app.mainloop()
