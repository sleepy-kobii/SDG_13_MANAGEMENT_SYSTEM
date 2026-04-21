import os, subprocess, sys
from tkinter import messagebox
import customtkinter as ctk
from data_manager import BUCKET_CARBON, BUCKET_RENEWABLE, list_user_content

APP_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = {k: os.path.join(APP_DIR, f"{v}.py") for k, v in {"categories": "categories", "renewable": "renewable_energy", "efficiency": "energy_efficiency", "recycle": "recycle_reduce_reuse", "trees": "plant_trees"}.items()}
ctk.set_appearance_mode("light")

ACTION_BUCKET_MAP = {"renewable": BUCKET_RENEWABLE, "efficiency": BUCKET_CARBON, "recycle": BUCKET_CARBON, "trees": BUCKET_CARBON}
LEGACY_RENEWABLE_TYPE = "renewable"

def launch(script, *args):
    if os.path.exists(script): subprocess.Popen([sys.executable, script, *args], cwd=APP_DIR)

class CarbonFootprintApp(ctk.CTk):
    ACTIONS = [("Switch to Renewable Energy", "renewable"), ("Enhance Energy Efficiency", "efficiency"), ("Reduce, Reuse, Recycle", "recycle"), ("Plant Trees", "trees")]

    def __init__(self, username):
        super().__init__()
        self.username = username
        self.title("Reducing Carbon Footprints for a Cooler World")
        self.geometry("480x780"); self.minsize(420, 680)
        self.grid_rowconfigure(0, weight=1); self.grid_columnconfigure(0, weight=1)

        main_card = ctk.CTkFrame(self, corner_radius=24, fg_color="white")
        main_card.grid(row=0, column=0, padx=16, pady=16, sticky="nsew")
        main_card.grid_rowconfigure(1, weight=1); main_card.grid_columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkFrame(main_card, height=140, fg_color="#7b2cbf", corner_radius=24)
        header.grid(row=0, column=0, sticky="nsew"); header.grid_propagate(False)
        ctk.CTkButton(header, text="←", font=("Segoe UI", 22, "bold"), fg_color="transparent", hover_color="#6a1b9a", 
                     width=44, height=44, command=self.go_back).place(x=22, y=32)
        ctk.CTkLabel(header, text="Reducing Carbon Footprints for a Cooler World", font=("Segoe UI", 19, "bold"), 
                    text_color="white", wraplength=340, justify="center").place(relx=0.5, y=36, anchor="n")
        ctk.CTkLabel(header, text="Explore climate-smart moves that stay on track", font=("Segoe UI", 13), 
                    text_color="white").place(relx=0.5, y=86, anchor="n")

        # List
        list_frame = ctk.CTkScrollableFrame(main_card, fg_color="#f0fff4", corner_radius=18)
        list_frame.grid(row=1, column=0, padx=20, pady=20, sticky="nsew")
        for title, action_type in self.ACTIONS:
            self._add_action_section(list_frame, title, action_type)

    def _add_action_section(self, parent, title, action_type):
        header_frame = ctk.CTkFrame(parent, fg_color="#E8F5E9", corner_radius=12)
        header_frame.pack(fill="x", padx=12, pady=(8, 4))
        ctk.CTkButton(header_frame, text=title, font=("Segoe UI", 15, "bold"), fg_color="transparent", text_color="#1B5E20", 
                     hover_color="#d9f5e0", anchor="w", command=lambda at=action_type: self.open_action(at)).pack(side="left", padx=16, pady=12)
        ctk.CTkLabel(header_frame, text="Fixed", fg_color="#388E3C", text_color="white", font=("Segoe UI", 12, "bold"), 
                    corner_radius=8, width=70).pack(side="right", padx=16, pady=12)

        suggestions_container = ctk.CTkFrame(parent, fg_color="white", corner_radius=12)
        suggestions_container.pack(fill="x", padx=12, pady=(0, 8))
        ctk.CTkLabel(suggestions_container, text="Your Suggestions", font=("Segoe UI", 14, "bold"), text_color="#1a237e").pack(anchor="w", padx=16, pady=(12, 4))
        suggestions_frame = ctk.CTkFrame(suggestions_container, fg_color="transparent")
        suggestions_frame.pack(fill="x", padx=12, pady=(0, 12))
        self._load_suggestions(suggestions_frame, action_type)
        ctk.CTkButton(parent, text="+ Add", font=("Segoe UI", 15, "bold"), fg_color="#7b2cbf", hover_color="#6a1b9a", 
                     width=320, height=52, corner_radius=26, command=lambda at=action_type: self.open_add_window(at)).pack(pady=(0, 16))

    def _load_suggestions(self, parent, action_type):
        for w in parent.winfo_children(): w.destroy()
        try:
            content = list_user_content(self.username)
            primary_bucket = ACTION_BUCKET_MAP.get(action_type, BUCKET_CARBON)
            items = list(content.get(primary_bucket, []))
            if action_type == LEGACY_RENEWABLE_TYPE:
                items.extend([e for e in content.get(BUCKET_CARBON, []) if e.get("type") == LEGACY_RENEWABLE_TYPE and e not in items])
                filtered = items
            elif primary_bucket == BUCKET_CARBON:
                filtered = [e for e in items if e.get("type") == action_type]
            else:
                filtered = items
            if not filtered:
                ctk.CTkLabel(parent, text="No custom suggestions yet. Use + Add to contribute.", font=("Segoe UI", 12), text_color="#546e7a").pack(pady=6)
                return
            for item in filtered:
                frame = ctk.CTkFrame(parent, fg_color="#eef4ff", corner_radius=10)
                frame.pack(fill="x", padx=6, pady=8)
                ctk.CTkLabel(frame, text=item.get("title", "Untitled"), font=("Segoe UI", 13, "bold"), text_color="#1a237e").pack(anchor="w", padx=12, pady=(10, 4))
                ctk.CTkLabel(frame, text=item.get("description", ""), font=("Segoe UI", 12), text_color="#37474f", wraplength=300, justify="left").pack(anchor="w", padx=12, pady=(0, 10))
        except Exception as e:
            messagebox.showerror("Error", f"Unable to load suggestions.\n{e}")

    def open_add_window(self, action_type):
        from data_manager import add_category_idea
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Add {self._get_action_name(action_type)} Idea")
        dialog.geometry("400x450+400+160")
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(fg_color="white")

        header = ctk.CTkFrame(dialog, height=70, fg_color="#7b2cbf", corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text=f"Add {self._get_action_name(action_type)} Idea", font=("Segoe UI", 16, "bold"), text_color="white").pack(pady=(20, 4))

        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=20, pady=16)
        
        ctk.CTkLabel(form_frame, text="Title", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(10, 4))
        title_entry = ctk.CTkEntry(form_frame, placeholder_text="Enter a concise headline")
        title_entry.pack(fill="x", pady=(0, 12))
        
        ctk.CTkLabel(form_frame, text="Description", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 4))
        description_text = ctk.CTkTextbox(form_frame, height=150)
        description_text.pack(fill="x", pady=(0, 12))

        def submit():
            title, desc = title_entry.get().strip(), description_text.get("1.0", "end").strip()
            if not title or not desc:
                messagebox.showerror("Missing Details", "Please provide both a title and description.")
                return
            try:
                bucket = ACTION_BUCKET_MAP.get(action_type, BUCKET_CARBON)
                add_category_idea(self.username, bucket, title, desc, contact="", type=action_type)
                messagebox.showinfo("Saved", f"{self._get_action_name(action_type)} idea added!")
                dialog.destroy()
                self.refresh_all_sections()
            except Exception as e:
                messagebox.showerror("Error", f"Unable to save the idea.\n{e}")

        button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        button_frame.pack(pady=10)
        ctk.CTkButton(button_frame, text="Save", font=("Segoe UI", 13, "bold"), fg_color="#7b2cbf", hover_color="#6a1b9a", width=120, height=40, command=submit).pack(side="left", padx=8)
        ctk.CTkButton(button_frame, text="Cancel", font=("Segoe UI", 13, "bold"), fg_color="#9e9e9e", hover_color="#757575", width=120, height=40, command=dialog.destroy).pack(side="left", padx=8)

    def _get_action_name(self, action_type):
        return {"renewable": "Renewable Energy", "efficiency": "Energy Efficiency", "recycle": "Recycling", "trees": "Tree Planting"}.get(action_type, action_type.replace("_", " ").title())

    def refresh_all_sections(self):
        self.destroy(); CarbonFootprintApp(self.username).mainloop()

    def go_back(self):
        self.destroy(); launch(SCRIPTS["categories"], self.username)

    def open_action(self, action_type):
        script_map = {"renewable": SCRIPTS["renewable"], "efficiency": SCRIPTS["efficiency"], "recycle": SCRIPTS["recycle"], "trees": SCRIPTS["trees"]}
        if action_type in script_map:
            self.destroy(); launch(script_map[action_type], self.username)

if __name__ == "__main__":
    username = sys.argv[1] if len(sys.argv) > 1 else "Guest"
    CarbonFootprintApp(username).mainloop()
