import os
import subprocess
import sys
from tkinter import messagebox

import customtkinter as ctk

from data_manager import get_user_profile, list_user_content, update_user_email

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DASHBOARD_SCRIPT = os.path.join(APP_DIR, "dashboard.py")

ctk.set_appearance_mode("light")


def launch(script: str, *args: str) -> None:
    """Launch a script with error handling."""
    try:
        if not os.path.exists(script):
            raise FileNotFoundError(f"Script not found: {script}")
        subprocess.Popen([sys.executable, script, *args], cwd=APP_DIR)
    except Exception as e:
        print(f"Error launching {script}: {e}")
        messagebox.showerror("Launch Error", f"Could not open: {os.path.basename(script)}")


class ProfileApp(ctk.CTk):
    def __init__(self, username: str) -> None:
        super().__init__()
        self.username = username

        self.title("Profile")
        self.geometry("480x720+320+40")
        self.resizable(False, False)
        self.configure(fg_color="#f5f5f5")

        # Load user data with error handling
        try:
            profile = get_user_profile(username) or {}
            self.email_var = ctk.StringVar(value=profile.get("email", ""))
            
            content = list_user_content(username)
            renewable_count = len(content.get("renewable_energy", []))
            community_count = len(content.get("communities", []))
            actions_count = len(content.get("actions", []))
            goals_count = len(content.get("goals", []))
            completed_count = len(content.get("completed", []))
        except Exception as e:
            print(f"Error loading profile data: {e}")
            self.email_var = ctk.StringVar(value="")
            renewable_count = community_count = actions_count = goals_count = completed_count = 0

        # Main container
        main_card = ctk.CTkFrame(self, width=420, height=660, corner_radius=24, fg_color="white")
        main_card.place(relx=0.5, rely=0.5, anchor="center")
        main_card.pack_propagate(False)

        # Header section
        header = ctk.CTkFrame(main_card, width=420, height=180, fg_color="#7b2cbf", corner_radius=24)
        header.place(x=0, y=0)
        header.pack_propagate(False)

        # Back button
        ctk.CTkButton(
            header,
            text="←",
            font=("Segoe UI", 20, "bold"),
            fg_color="transparent",
            hover_color="#6a1b9a",
            width=44,
            height=44,
            command=self.go_back,
        ).place(x=24, y=24)

        # Profile icon and text
        profile_icon_frame = ctk.CTkFrame(header, fg_color="transparent")
        profile_icon_frame.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            profile_icon_frame,
            text="👤",
            font=("Segoe UI", 48)
        ).pack()

        ctk.CTkLabel(
            profile_icon_frame,
            text="Profile",
            font=("Segoe UI", 24, "bold"),
            text_color="white"
        ).pack(pady=(8, 0))

        ctk.CTkLabel(
            profile_icon_frame,
            text=self.username,
            font=("Segoe UI", 16),
            text_color="#e0d0ff"
        ).pack()

        # Scrollable content area
        content_frame = ctk.CTkScrollableFrame(
            main_card,
            width=380,
            height=440,
            fg_color="transparent",
            corner_radius=0
        )
        content_frame.place(x=20, y=200)

        # Email section
        email_card = ctk.CTkFrame(content_frame, width=380, height=140, corner_radius=16, fg_color="#f3f0ff")
        email_card.pack(pady=(0, 16), fill="x")
        email_card.pack_propagate(False)

        ctk.CTkLabel(
            email_card,
            text="📧 Email Address",
            font=("Segoe UI", 14, "bold"),
            text_color="#4527a0",
            anchor="w"
        ).place(x=20, y=16)

        self.email_entry = ctk.CTkEntry(
            email_card,
            textvariable=self.email_var,
            width=340,
            height=40,
            corner_radius=10,
            font=("Segoe UI", 12),
            placeholder_text="Enter your email address"
        )
        self.email_entry.place(x=20, y=50)

        ctk.CTkButton(
            email_card,
            text="💾 Save",
            font=("Segoe UI", 12, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=100,
            height=36,
            corner_radius=10,
            command=self.save_email,
        ).place(x=260, y=96)

        # Activity stats section
        stats_card = ctk.CTkFrame(content_frame, width=380, corner_radius=16, fg_color="#f7faff")
        stats_card.pack(pady=(0, 16), fill="x")

        ctk.CTkLabel(
            stats_card,
            text="📊 Your Activity",
            font=("Segoe UI", 14, "bold"),
            text_color="#274064",
            anchor="w"
        ).pack(anchor="w", padx=20, pady=(16, 12))

        # Stats grid
        stats_data = [
            ("🌱", "Renewable Ideas", renewable_count, "#4caf50"),
            ("👥", "Communities", community_count, "#2196f3"),
            ("🏁", "Action Plans", actions_count, "#ff9800"),
            ("🎯", "Active Goals", goals_count, "#9c27b0"),
            ("✅", "Completed", completed_count, "#4caf50")
        ]

        for icon, label, count, color in stats_data:
            stat_row = ctk.CTkFrame(stats_card, fg_color="transparent")
            stat_row.pack(fill="x", padx=20, pady=4)

            # Icon and label
            left_frame = ctk.CTkFrame(stat_row, fg_color="transparent")
            left_frame.pack(side="left")

            ctk.CTkLabel(
                left_frame,
                text=icon,
                font=("Segoe UI", 16),
                width=30
            ).pack(side="left", padx=(0, 8))

            ctk.CTkLabel(
                left_frame,
                text=label,
                font=("Segoe UI", 12),
                text_color="#274064",
                anchor="w"
            ).pack(side="left")

            # Count badge
            count_badge = ctk.CTkFrame(stat_row, fg_color=color, corner_radius=12)
            count_badge.pack(side="right")

            ctk.CTkLabel(
                count_badge,
                text=str(count),
                font=("Segoe UI", 12, "bold"),
                text_color="white",
                width=40
            ).pack(padx=12, pady=4)

        # Add spacing at bottom
        ctk.CTkLabel(stats_card, text="", height=12).pack()

        # Account settings section
        settings_card = ctk.CTkFrame(content_frame, width=380, corner_radius=16, fg_color="#fff3e0")
        settings_card.pack(pady=(0, 16), fill="x")

        ctk.CTkLabel(
            settings_card,
            text="⚙️ Account Settings",
            font=("Segoe UI", 14, "bold"),
            text_color="#e65100",
            anchor="w"
        ).pack(anchor="w", padx=20, pady=(16, 12))

        ctk.CTkButton(
            settings_card,
            text="🔒 Change Password",
            font=("Segoe UI", 12),
            fg_color="transparent",
            hover_color="#ffe0b2",
            text_color="#e65100",
            border_width=2,
            border_color="#ffb74d",
            anchor="w",
            height=40,
            command=lambda: messagebox.showinfo("Coming Soon", "Password change feature coming soon!")
        ).pack(fill="x", padx=20, pady=(0, 8))

        ctk.CTkButton(
            settings_card,
            text="🗑️ Delete Account",
            font=("Segoe UI", 12),
            fg_color="transparent",
            hover_color="#ffcdd2",
            text_color="#c62828",
            border_width=2,
            border_color="#ef5350",
            anchor="w",
            height=40,
            command=self.confirm_delete_account
        ).pack(fill="x", padx=20, pady=(0, 16))

        # Keyboard shortcuts
        self.bind("<Escape>", lambda e: self.go_back())
        self.bind("<Control-s>", lambda e: self.save_email())

    def save_email(self) -> None:
        """Save email address with validation."""
        email = self.email_var.get().strip()
        
        # Basic email validation
        if email and "@" not in email:
            messagebox.showerror("Invalid Email", "Please enter a valid email address.")
            return
        
        try:
            update_user_email(self.username, email)
            messagebox.showinfo("Success", "✅ Email address updated successfully!")
            
            # Visual feedback
            original_color = self.email_entry.cget("fg_color")
            self.email_entry.configure(fg_color="#c8e6c9")
            self.after(1000, lambda: self.email_entry.configure(fg_color=original_color))
            
        except Exception as exc:
            messagebox.showerror("Error", f"Unable to update email.\n\n{exc}")

    def confirm_delete_account(self) -> None:
        """Show confirmation dialog for account deletion."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Confirm Account Deletion")
        dialog.geometry("380x240")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - dialog.winfo_width()) // 2
        y = self.winfo_y() + (self.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        ctk.CTkLabel(
            dialog,
            text="⚠️",
            font=("Segoe UI", 48)
        ).pack(pady=(24, 8))
        
        ctk.CTkLabel(
            dialog,
            text="Delete Your Account?",
            font=("Segoe UI", 16, "bold")
        ).pack(pady=8)
        
        ctk.CTkLabel(
            dialog,
            text="This action cannot be undone.\nAll your data will be permanently deleted.",
            font=("Segoe UI", 12),
            text_color="gray"
        ).pack(pady=8)
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            command=dialog.destroy,
            fg_color="gray",
            hover_color="#5a5a5a",
            width=140,
            height=40,
            corner_radius=10
        ).pack(side="left", padx=8)
        
        ctk.CTkButton(
            btn_frame,
            text="Delete Account",
            command=lambda: [dialog.destroy(), messagebox.showinfo("Coming Soon", "Account deletion feature coming soon!")],
            fg_color="#c62828",
            hover_color="#b71c1c",
            width=140,
            height=40,
            corner_radius=10
        ).pack(side="left", padx=8)

    def go_back(self) -> None:
        """Return to dashboard."""
        self.destroy()
        launch(DASHBOARD_SCRIPT, self.username)


if __name__ == "__main__":
    username = sys.argv[1] if len(sys.argv) > 1 else "Guest"
    app = ProfileApp(username)
    app.mainloop()