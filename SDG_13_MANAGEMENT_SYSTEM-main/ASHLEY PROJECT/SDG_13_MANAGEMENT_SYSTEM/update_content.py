import os
import subprocess
import sys
from tkinter import messagebox
from typing import Optional

import customtkinter as ctk

from data_manager import (
    BUCKET_ACTIONS,
    BUCKET_CARBON,
    BUCKET_COMMUNITIES,
    BUCKET_GOALS,
    BUCKET_GREENER,
    BUCKET_RENEWABLE,
    BUCKET_SOLUTIONS,
    list_user_content,
    update_item,
)

APP_DIR = os.path.dirname(os.path.abspath(__file__))
HOME_SCRIPT = os.path.join(APP_DIR, "home.py")

ctk.set_appearance_mode("light")

CATEGORY_CONFIG = {
    "Renewable Energy Ideas": {
        "bucket": BUCKET_RENEWABLE,
        "fields": [
            ("title", "Title", "entry"),
            ("description", "Description", "text"),
        ],
    },
    "Community Groups": {
        "bucket": BUCKET_COMMUNITIES,
        "fields": [
            ("name", "Name", "entry"),
            ("contact", "Contact", "entry"),
            ("description", "Description", "text"),
        ],
    },
    "Action Plans": {
        "bucket": BUCKET_ACTIONS,
        "fields": [
            ("title", "Title", "entry"),
            ("description", "Description", "text"),
        ],
    },
    "Goals": {
        "bucket": BUCKET_GOALS,
        "fields": [
            ("title", "Title", "entry"),
            ("description", "Description", "text"),
            ("target_date", "Target Date", "entry"),
        ],
    },
    "Carbon Footprint Ideas": {
        "bucket": BUCKET_CARBON,
        "fields": [
            ("title", "Title", "entry"),
            ("description", "Description", "text"),
        ],
    },
    "Greener Planet Ideas": {
        "bucket": BUCKET_GREENER,
        "fields": [
            ("title", "Title", "entry"),
            ("description", "Description", "text"),
        ],
    },
    "Climate Solutions Ideas": {
        "bucket": BUCKET_SOLUTIONS,
        "fields": [
            ("title", "Title", "entry"),
            ("description", "Description", "text"),
        ],
    },
}


def launch(script: str, *args: str) -> None:
    subprocess.Popen([sys.executable, script, *args], cwd=APP_DIR)


class UpdateContentApp(ctk.CTk):
    def __init__(self, username: str) -> None:
        super().__init__()
        self.username = username

        self.title("Update Entries")
        self.geometry("520x760+320+20")
        self.resizable(True, True)

        try:
            self.content = list_user_content(username)
            print(f"DEBUG: Loaded content keys: {list(self.content.keys())}")
            print(f"DEBUG: Renewable items count: {len(self.content.get(BUCKET_RENEWABLE, []))}")
        except Exception as exc:
            messagebox.showerror("Data Error", f"Unable to load user content.\n{exc}")
            self.content = {
                BUCKET_RENEWABLE: [],
                BUCKET_COMMUNITIES: [],
                BUCKET_CARBON: [],
                BUCKET_GREENER: [],
                BUCKET_SOLUTIONS: [],
                BUCKET_ACTIONS: [],
                BUCKET_GOALS: [],
            }

        self.category_var = ctk.StringVar(value=list(CATEGORY_CONFIG.keys())[0])
        self.item_var = ctk.StringVar(value="")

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
        ctk.CTkLabel(header, text="Update Entries", font=("Segoe UI", 22, "bold"), text_color="white").place(x=98, y=44)
        ctk.CTkLabel(header, text="Edit your custom contributions", font=("Segoe UI", 12), text_color="white").place(x=98, y=78)

        selector_frame = ctk.CTkFrame(main_card, fg_color="#f4f1ff", corner_radius=18)
        selector_frame.place(relx=0.5, y=190, anchor="center")

        ctk.CTkLabel(selector_frame, text="Category", font=("Segoe UI", 12, "bold"), text_color="#4527a0").grid(row=0, column=0, padx=16, pady=(16, 6), sticky="w")
        categories_menu = ctk.CTkOptionMenu(selector_frame, variable=self.category_var, values=list(CATEGORY_CONFIG.keys()), command=lambda _: self.refresh_items())
        categories_menu.grid(row=1, column=0, padx=16, pady=(0, 16), sticky="ew")

        ctk.CTkLabel(selector_frame, text="Item", font=("Segoe UI", 12, "bold"), text_color="#4527a0").grid(row=0, column=1, padx=16, pady=(16, 6), sticky="w")
        self.items_menu = ctk.CTkOptionMenu(selector_frame, variable=self.item_var, values=[""], command=lambda _: self.populate_fields())
        self.items_menu.grid(row=1, column=1, padx=16, pady=(0, 16), sticky="ew")

        selector_frame.grid_columnconfigure(0, weight=1)
        selector_frame.grid_columnconfigure(1, weight=1)

        self.form_frame = ctk.CTkFrame(main_card, width=400, height=360, corner_radius=18, fg_color="#f9f9ff")
        self.form_frame.place(relx=0.5, rely=0.63, anchor="center")

        self.fields = {}
        self.info_label = None
        self._show_info_message("Select an item to edit")

        ctk.CTkButton(
            main_card,
            text="Save Changes",
            font=("Segoe UI", 15, "bold"),
            fg_color="#7b2cbf",
            hover_color="#6a1b9a",
            width=360,
            height=52,
            corner_radius=26,
            command=self.save_changes,
        ).place(relx=0.5, rely=0.9, anchor="center")

        self.refresh_items()

    def refresh_items(self) -> None:
        category_label = self.category_var.get()
        config = CATEGORY_CONFIG[category_label]
        bucket = config["bucket"]

        self.active_items = self.content.get(bucket, [])
        if not self.active_items:
            self.items_menu.configure(values=["No entries"], state="disabled")
            self.item_var.set("No entries")
            self._show_info_message("No items available in this category.")
            return

        options = [item.get("title") or item.get("name") or "Untitled" for item in self.active_items]
        indexed_options = [f"{idx + 1}. {label}" for idx, label in enumerate(options)]
        self.items_menu.configure(values=indexed_options, state="normal")
        self.item_var.set(indexed_options[0])
        self.populate_fields()

    def clear_form(self) -> None:
        for widget in self.form_frame.winfo_children():
            widget.destroy()
        self.fields.clear()
        self.info_label = None

    def _show_info_message(self, message: str) -> None:
        self.clear_form()
        self.info_label = ctk.CTkLabel(
            self.form_frame,
            text=message,
            font=("Segoe UI", 13),
            text_color="#5a6170",
        )
        self.info_label.place(relx=0.5, rely=0.5, anchor="center")

    def populate_fields(self) -> None:
        if not self.items_menu.cget("state") == "normal":
            return
        index = self.get_selected_index()
        if index is None or index >= len(self.active_items):
            return
        item = self.active_items[index]

        self.clear_form()
        config = CATEGORY_CONFIG[self.category_var.get()]

        for row, (key, label, control_type) in enumerate(config["fields"]):
            ctk.CTkLabel(self.form_frame, text=label, font=("Segoe UI", 12, "bold"), text_color="#3a3f58").grid(row=row * 2, column=0, padx=20, pady=(16 if row == 0 else 12, 4), sticky="w")
            if control_type == "entry":
                entry = ctk.CTkEntry(self.form_frame, width=320)
                entry.insert(0, item.get(key, ""))
                entry.grid(row=row * 2 + 1, column=0, padx=20, sticky="ew")
                self.fields[key] = entry
            elif control_type == "text":
                textbox = ctk.CTkTextbox(self.form_frame, width=320, height=120)
                textbox.insert("1.0", item.get(key, ""))
                textbox.grid(row=row * 2 + 1, column=0, padx=20, sticky="ew")
                self.fields[key] = textbox

        self.form_frame.grid_columnconfigure(0, weight=1)

    def get_selected_index(self) -> Optional[int]:
        value = self.item_var.get()
        if not value or value == "No entries":
            return None
        try:
            index = int(value.split(".", 1)[0]) - 1
            return index
        except (ValueError, IndexError):
            return None

    def save_changes(self) -> None:
        index = self.get_selected_index()
        if index is None:
            messagebox.showerror("No Item", "Select an item to update.")
            return

        item = self.active_items[index]
        config = CATEGORY_CONFIG[self.category_var.get()]
        bucket = config["bucket"]

        updates = {}
        for key, _label, control_type in config["fields"]:
            widget = self.fields.get(key)
            if not widget:
                continue
            if control_type == "entry":
                value = widget.get().strip()
            else:
                value = widget.get("1.0", "end").strip()
            updates[key] = value

        if not update_item(self.username, bucket, item.get("id"), updates):
            messagebox.showerror("Update Failed", "Unable to update the selected item.")
            return

        messagebox.showinfo("Updated", "Changes saved successfully.")
        self.content = list_user_content(self.username)
        self.refresh_items()

    def go_back(self) -> None:
        self.destroy()
        launch(HOME_SCRIPT, self.username)


if __name__ == "__main__":
    username = sys.argv[1] if len(sys.argv) > 1 else "Guest"
    app = UpdateContentApp(username)
    app.mainloop()
