import os
import subprocess
import sys
from tkinter import messagebox

import customtkinter as ctk

from data_manager import add_community_group, list_all_communities, delete_community_group

APP_DIR = os.path.dirname(os.path.abspath(__file__))
CATEGORIES_SCRIPT = os.path.join(APP_DIR, "categories.py")

ctk.set_appearance_mode("light")


def launch(script: str, *args: str) -> None:
    subprocess.Popen([sys.executable, script, *args], cwd=APP_DIR)


class CommunitiesApp(ctk.CTk):
    DEFAULT_GROUPS = [
        {
            "name": "Community Climate Corps",
            "contact": "volunteers@ccc.org",
            "description": "Grassroots volunteers supporting local mitigation and adaptation projects.",
        },
        {
            "name": "Youth for Earth",
            "contact": "@youth4earth",
            "description": "Youth-led climate literacy and activism network hosting monthly meetups.",
        },
        {
            "name": "Coastal Guardians",
            "contact": "info@coastalguardians.net",
            "description": "Community watchdog protecting mangroves and coastal ecosystems from degradation.",
        },
    ]

    def __init__(self, username: str) -> None:
        super().__init__()
        self.username = username

        self.title("Empowering Communities")
        self.geometry("460x720+320+40")
        self.resizable(True, True)

        main_card = ctk.CTkFrame(self, width=400, height=660, corner_radius=24, fg_color="white")
        main_card.place(relx=0.5, rely=0.5, anchor="center")

        # Wider header to accommodate long text
        header = ctk.CTkFrame(main_card, width=400, height=140, fg_color="#7b2cbf", corner_radius=24)
        header.place(x=0, y=0)
        
        # Back button (top-left)
        ctk.CTkButton(
            header,
            text="←",
            font=("Segoe UI", 18, "bold"),
            fg_color="transparent",
            hover_color="#6a1b9a",
            width=44,
            height=44,
            command=self.go_back
        ).place(x=24, y=36)  # Centered vertically
        
        # Title (wrapped to fit)
        ctk.CTkLabel(
            header, 
            text="Empowering Communities", 
            font=("Segoe UI", 16, "bold"), 
            text_color="white",
            wraplength=300  # Prevents cutoff
        ).place(x=90, y=36)
        
        # Subtitle
        ctk.CTkLabel(
            header, 
            text="Explore local groups and keep the momentum", 
            font=("Segoe UI", 11), 
            text_color="white"
        ).place(x=90, y=72)

        self.list_frame = ctk.CTkScrollableFrame(main_card, width=360, height=460, corner_radius=18, fg_color="#fff8f2")
        self.list_frame.place(relx=0.5, rely=0.56, anchor="center")

        ctk.CTkButton(
            main_card,
            text="+ Add New Group",
            font=("Segoe UI", 15, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=320,
            height=52,
            corner_radius=26,
            command=self.open_add_dialog,
        ).place(relx=0.5, rely=0.9, anchor="center")

        self.populate_groups()

    def populate_groups(self) -> None:
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        for group in self.DEFAULT_GROUPS:
            self._create_group_card(group, fixed=True)

        all_communities = list_all_communities(self.username)
        for group in all_communities:
            self._create_group_card(group, fixed=False)

    def _create_group_card(self, group: dict, *, fixed: bool) -> None:
        card = ctk.CTkFrame(self.list_frame, fg_color="#ffffff", corner_radius=14)
        card.pack(fill="x", padx=12, pady=10)

        header_frame = ctk.CTkFrame(card, fg_color="transparent")
        header_frame.pack(fill="x", padx=16, pady=(12, 4))
        ctk.CTkLabel(header_frame, text=group.get("name", "Unnamed"), font=("Segoe UI", 15, "bold"), text_color="#4a2b74").pack(side="left")
        
        if fixed:
            badge_text = "Fixed"
            badge_color = "#388E3C"
        elif group.get("is_owner", False):
            badge_text = "Yours"
            badge_color = "#7b2cbf"
        else:
            badge_text = f"By: {group.get('owner', 'Unknown')}"
            badge_color = "#1976D2"
        
        ctk.CTkLabel(header_frame, text=badge_text, font=("Segoe UI", 11, "bold"), text_color="white", fg_color=badge_color, corner_radius=8, width=90).pack(side="right")

        ctk.CTkLabel(card, text=f"Contact: {group.get('contact', 'N/A')}", font=("Segoe UI", 12, "bold"), text_color="#37474f").pack(anchor="w", padx=16, pady=(0, 4))
        ctk.CTkLabel(card, text=group.get("description", ""), font=("Segoe UI", 12), text_color="#455a64", wraplength=300, justify="left").pack(anchor="w", padx=16, pady=(0, 8))

        if not fixed and group.get("is_owner", False):
            btn_frame = ctk.CTkFrame(card, fg_color="transparent")
            btn_frame.pack(anchor="e", padx=16, pady=(0, 10))
            ctk.CTkButton(
                btn_frame,
                text="🗑 Delete",
                font=("Segoe UI", 11),
                fg_color="#d32f2f",
                hover_color="#b71c1c",
                width=80,
                height=28,
                corner_radius=8,
                command=lambda g=group: self.delete_group(g)
            ).pack(side="right")

    def delete_group(self, group: dict) -> None:
        group_id = group.get("id")
        if not group_id:
            messagebox.showerror("Error", "Cannot delete this group.")
            return
        if not messagebox.askyesno("Confirm Delete", f"Delete '{group.get('name', 'this group')}'?"):
            return
        try:
            delete_community_group(self.username, group_id)
            messagebox.showinfo("Deleted", "Community group deleted successfully!")
            self.populate_groups()
        except PermissionError as e:
            messagebox.showerror("Permission Denied", str(e))
        except Exception as exc:
            messagebox.showerror("Error", f"Unable to delete.\n{exc}")

    def open_add_dialog(self) -> None:
        dialog = ctk.CTkToplevel(self)
        dialog.title("Add Community Group")
        dialog.geometry("380x400+380+120")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Group Name", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(20, 6))
        name_entry = ctk.CTkEntry(dialog, width=320, placeholder_text="E.g. River Watch Alliance")
        name_entry.pack(padx=20)

        ctk.CTkLabel(dialog, text="Contact Info", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(16, 6))
        contact_entry = ctk.CTkEntry(dialog, width=320, placeholder_text="Email, phone, or link")
        contact_entry.pack(padx=20)

        ctk.CTkLabel(dialog, text="Description", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(16, 6))
        description_text = ctk.CTkTextbox(dialog, width=320, height=140)
        description_text.pack(padx=20)

        # Button container
        button_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        button_frame.pack(pady=20)

        # Save button
        ctk.CTkButton(
            button_frame,
            text="Save",
            font=("Segoe UI", 13, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=140,
            height=35,
            command=lambda: self.submit_group(name_entry, contact_entry, description_text, dialog)
        ).pack(side="left", padx=8)

        # Cancel button
        ctk.CTkButton(
            button_frame,
            text="Cancel",
            font=("Segoe UI", 13, "bold"),
            fg_color="#9e9e9e",
            hover_color="#757575",
            width=140,
            height=35,
            command=dialog.destroy
        ).pack(side="left", padx=8)

    def submit_group(self, name_entry, contact_entry, description_text, dialog):
        """Handle group submission"""
        name = name_entry.get().strip()
        contact = contact_entry.get().strip()
        description = description_text.get("1.0", "end").strip()
        
        if not name or not description:
            messagebox.showerror("Missing Details", "Please provide at least a name and description.")
            return
            
        try:
            add_community_group(self.username, name, contact, description)
            messagebox.showinfo("Saved", "Community group added successfully!")
            dialog.destroy()
            self.populate_groups()
        except ValueError as e:
            messagebox.showerror("User Error", f"User not found: {e}")
            return
        except Exception as exc:
            messagebox.showerror("Error", f"Unable to save the group.\n{exc}")
            return

    def go_back(self) -> None:
        self.destroy()
        launch(CATEGORIES_SCRIPT, self.username)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        messagebox.showerror("Error", "No username provided!")
        exit(1)
    
    username = sys.argv[1]
    
    try:
        from data_manager import get_user_profile
        user_profile = get_user_profile(username)
        if not user_profile:
            messagebox.showerror("Error", f"User '{username}' not found. Please sign up first.")
            exit(1)
    except ImportError:
        pass
    
    app = CommunitiesApp(username)
    app.mainloop()