import os
import subprocess
import sys
import customtkinter as ctk

APP_DIR = os.path.dirname(os.path.abspath(__file__))
HOME_SCRIPT = os.path.join(APP_DIR, "home.py")
CARBON_SCRIPT = os.path.join(APP_DIR, "carbon_footprint.py")
COMMUNITIES_SCRIPT = os.path.join(APP_DIR, "communities.py")
PLANET_SCRIPT = os.path.join(APP_DIR, "greener_planet.py")
SOLUTIONS_SCRIPT = os.path.join(APP_DIR, "climate_solutions.py")

ctk.set_appearance_mode("light")

def launch(script: str, *args: str) -> None:
    """Launch a new script and properly close current window"""
    subprocess.Popen([sys.executable, script, *args], cwd=APP_DIR)

class CategoriesApp(ctk.CTk):
    def __init__(self, username: str) -> None:
        super().__init__()
        self.username = username
        self.title("Climate Action Categories")
        self.geometry("460x720+320+40")
        self.resizable(True, True)

        # Main card with shadow effect
        main_card = ctk.CTkFrame(
            self,
            width=400,
            height=660,
            corner_radius=24,
            fg_color="white",
            border_width=1,
            border_color="#e0e0e0"
        )
        main_card.place(relx=0.5, rely=0.5, anchor="center")

        # Purple header
        header = ctk.CTkFrame(main_card, width=400, height=120, fg_color="#7b2cbf", corner_radius=24)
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
        ).place(x=24, y=32)

        ctk.CTkLabel(
            header,
            text="Climate Action Categories",
            font=("Segoe UI", 20, "bold"),
            text_color="white",
        ).place(x=90, y=40)

        ctk.CTkLabel(
            header,
            text="Explore core areas and contribute your ideas",
            font=("Segoe UI", 12),
            text_color="white",
        ).place(x=90, y=72)

        # Buttons container
        btn_frame = ctk.CTkFrame(main_card, fg_color="transparent", width=360, height=420)
        btn_frame.place(relx=0.5, rely=0.6, anchor="center")

        self._make_button(
            btn_frame,
            icon="🍃",
            text="Reducing Carbon Footprints for a Cooler World",
            fg="#2E7D32",
            hover="#1B5E20",
            command=self.open_carbon,
        )
        self._make_button(
            btn_frame,
            icon="👥",
            text="Empowering Communities to Fight Climate Change",
            fg="#1565C0",
            hover="#0D47A1",
            command=self.open_communities,
        )
        self._make_button(
            btn_frame,
            icon="🌎",
            text="Building a Greener, Safer Planet",
            fg="#00695C",
            hover="#004D40",
            command=self.open_planet,
        )
        self._make_button(
            btn_frame,
            icon="💡",
            text="Climate Solutions for a Better Tomorrow",
            fg="#E65100",
            hover="#BF360C",
            command=self.open_solutions,
        )

    def _make_button(self, parent: ctk.CTkFrame, *, icon: str, text: str, fg: str, hover: str, command) -> None:
        wrapper = ctk.CTkFrame(parent, fg_color="transparent")
        wrapper.pack(fill="x", pady=12)

        emoji_label = ctk.CTkLabel(wrapper, text=icon, font=("Segoe UI", 24), text_color="black")
        emoji_label.pack(anchor="center", pady=(0, 6))

        btn = ctk.CTkButton(
            wrapper,
            text=text,
            font=("Segoe UI", 13, "bold"),
            fg_color=fg,
            hover_color=hover,
            width=340,
            height=58,
            corner_radius=24,
            command=command,
        )
        btn.pack(fill="x", padx=10)

    def go_back(self) -> None:
        self.destroy()
        launch(HOME_SCRIPT, self.username)

    def open_carbon(self) -> None:
        self.destroy()
        launch(CARBON_SCRIPT, self.username)

    def open_communities(self) -> None:
        self.destroy()
        launch(COMMUNITIES_SCRIPT, self.username)

    def open_planet(self) -> None:
        self.destroy()
        launch(PLANET_SCRIPT, self.username)

    def open_solutions(self) -> None:
        self.destroy()
        launch(SOLUTIONS_SCRIPT, self.username)

if __name__ == "__main__":
    username = sys.argv[1] if len(sys.argv) > 1 else "Guest"
    app = CategoriesApp(username)
    app.mainloop()