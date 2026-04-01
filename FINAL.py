import tkinter as tk
import tkinter.ttk as ttk
from tkinter import messagebox
import sqlite3
import datetime
from tkinter import font
import os

# Get the script directory for loading resources
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

conn = sqlite3.connect("petUser.db")
cursor = conn.cursor()

# --- Ensure all tables exist before any frame is created ---
cursor.execute("""
    CREATE TABLE IF NOT EXISTS Owner (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        address TEXT NOT NULL,
        phone INTEGER NOT NULL
    )
""")
cursor.execute("""
    CREATE TABLE IF NOT EXISTS Pets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        petName TEXT UNIQUE NOT NULL,
        petType TEXT NOT NULL,
        breed TEXT,
        age INTEGER NOT NULL,
        sex TEXT NOT NULL,
        owner_id INTEGER,
        FOREIGN KEY(owner_id) REFERENCES Owner(id)
    )
""")
cursor.execute("""
    CREATE TABLE IF NOT EXISTS VaccineRecords (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        petName TEXT,
        vaccDate DATE,
        vaccType TEXT,
        LotNum TEXT,
        veterinarian TEXT,
        FOREIGN KEY(petName) REFERENCES Pets(petName)
    )
""")
cursor.execute("""
    CREATE TABLE IF NOT EXISTS MedicalRecords (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        petName TEXT,
        recordDate DATE,
        diagnosis TEXT,
        treatment TEXT,
        veterinarian TEXT,
        FOREIGN KEY(petName) REFERENCES Pets(petName)
        )
""")
conn.commit()
# ----------------------------END-------------------------------

class PetVaccinationTracker(tk.Tk):
    def __init__(self):
        super().__init__()
        self.geometry("820x530")
        self.resizable(True , True)
        self.title("Pet Vaccination Tracker")
        self.configure(bg="white")
        image_path = os.path.join(SCRIPT_DIR, 'assets', 'Paw.png')
        self.iconphoto(False, tk.PhotoImage(file=image_path))

        self.frames = {}
        container = tk.Frame(self)
        container.pack(fill="both", expand=True)

        for F in (HomeFrame, HomeScreenFrame, PetsFrame, VaccineFrame, MedicalRecordsFrame):
            frame = F(container, self)
            self.frames[F] = frame
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        cursor.execute("SELECT COUNT(*) FROM Owner")
        owner_count = cursor.fetchone()[0]
        if owner_count > 0:
            self.show_frame(HomeScreenFrame)
        else:
            self.show_frame(HomeFrame)

    def show_frame(self, cont):
        frame = self.frames[cont]
        frame.tkraise()

def create_bars_and_navbar(frame, controller, active="Home"):
    #TOP BAR
    topbar = tk.Frame(frame, bg="#4695a1", width=800, height=55)
    topbar.pack(side="top", fill="x")

    #NAVIGATION BAR
    nav_buttons = [
        ("Home", HomeScreenFrame, 310, "🏠"),
        ("Pets", PetsFrame, 410, "🐶"),
        ("Vaccine", VaccineFrame, 510, "💉"),
        ("Medical Records", MedicalRecordsFrame, 615, "📋")
    ]
    
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("CreativeNav.TButton",
                    foreground="#004c4c", background="#4695a1", font=("Georgia", 12, "bold"), borderwidth=0,
                    focusthickness=5,focuscolor="#66b2b2",padding=0)
    style.map("CreativeNav.TButton",
              background=[("active", "#64acac"), ("!active", "#4695a1")],
              foreground=[("active", "#fff"), ("!active", "white")])

    for text, target, xpos, icon in nav_buttons:
        is_active = (active == text)
        btn_bg = "#004c4c"
        btn_fg = "#4695a1"
        btn_style = "CreativeNav.TButton"
        btn_width = 170 if text == "Medical Records" else 105
        btn = ttk.Button(
            topbar,
            text=f"{icon} {text}",
            style=btn_style,
            command=lambda t=target: controller.show_frame(t)
        )
        btn.place(x=xpos, y=10, width=btn_width, height=40)
        btn.configure(style=btn_style)
        btn.state(["!disabled"])
        btn.tk.call("ttk::style", "configure", btn_style, "background", btn_bg, "foreground", btn_fg)

    # Sidebar (Only for HomeScreenFrame)
    if isinstance(frame, HomeScreenFrame):
        sidebar = tk.Frame(frame, bg="#b2d8d8",  width=200, height=440)
        sidebar.pack(side="left", fill="y")
        frame.sidebar = sidebar #Will be used in HomeScreenFrame

# CRUD FUNCTIONS
def delete_record(table, pk_column, pk_value, refresh_callback=None, controller=None):
    confirm = messagebox.askyesno("Confirm Deletion", "Are you sure you want to delete this pet?")
    if confirm:
        if table == "Pets":
            # Directly use petName as the key
            pet_name = pk_value
            cursor.execute("DELETE FROM VaccineRecords WHERE petName = ?", (pet_name,))
            cursor.execute("DELETE FROM MedicalRecords WHERE petName = ?", (pet_name,))
        cursor.execute(f"DELETE FROM {table} WHERE {pk_column} = ?", (pk_value,))
        conn.commit()
        messagebox.showinfo("Deleted", "Record deleted successfully.")
        
        # If deleting a pet, refresh all dropdowns in other frames
        if table == "Pets" and controller:
            # Refresh dropdowns in Vaccine and Medical Records frames
            if hasattr(controller.frames[VaccineFrame], 'update_pet_dropdown'):
                controller.frames[VaccineFrame].update_pet_dropdown()
            if hasattr(controller.frames[MedicalRecordsFrame], 'update_pet_dropdown'):
                controller.frames[MedicalRecordsFrame].update_pet_dropdown()
        
        if refresh_callback:
            refresh_callback()

def edit_record(table, pk_column, pk_value, fields, refresh_callback=None):
    import datetime

    edit_win = tk.Toplevel()
    edit_win.title("Edit Record")
    edit_win.geometry("400x320")
    edit_win.configure(bg="#4695a1")
    edit_win.resizable(False, False)
    edit_win.iconphoto(False, tk.PhotoImage(file=os.path.join(SCRIPT_DIR, 'assets', '2.png')))

    entries = {}
    for idx, (field, label, value) in enumerate(fields):
        tk.Label(edit_win, text=label, bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 12, "bold")).place(x=20, y=30 + idx*40)
        if field == "petType":
            entry = ttk.Combobox(edit_win, values=["Dog", "Cat", "Fish", "Bird", "Other"], state="readonly", width=28)
            entry.set(value)
            entry.place(x=180, y=30 + idx*40)
        else:
            entry = tk.Entry(edit_win, width=30)
            entry.place(x=180, y=30 + idx*40)
            entry.insert(0, value)
        # Disable petName editing for VaccineRecords and MedicalRecords
        if field == "petName" and table in ("VaccineRecords", "MedicalRecords"):
            entry.config(state="readonly")
        entries[field] = entry

    def save_changes():
        new_values = [entries[field].get().strip() for field, _, _ in fields]
        if any(not val for val in new_values):
            messagebox.showwarning("Input Error", "All fields are required.")
            return
        # Date validation for VaccineRecords and MedicalRecords
        if table == "VaccineRecords":
            try:
                idx = [f[0] for f in fields].index("vaccDate")
                datetime.datetime.strptime(new_values[idx], "%Y-%m-%d")
            except (ValueError, IndexError):
                messagebox.showerror("Input Error", "Vaccine Date must be a valid date in YYYY-MM-DD format.")
                return
        if table == "MedicalRecords":
            try:
                idx = [f[0] for f in fields].index("recordDate")
                datetime.datetime.strptime(new_values[idx], "%Y-%m-%d")
            except (ValueError, IndexError):
                messagebox.showerror("Input Error", "Record Date must be a valid date in YYYY-MM-DD format.")
                return
        set_clause = ", ".join([f"{field}=?" for field, _, _ in fields])
        # If editing Pets and petName is being changed, update related tables
        if table == "Pets":
            petname_idx = next((i for i, (f, _, _) in enumerate(fields) if f == "petName"), None)
            if petname_idx is not None:
                old_petname = fields[petname_idx][2]
                new_petname = new_values[petname_idx]
                if old_petname != new_petname:
                    cursor.execute("UPDATE VaccineRecords SET petName=? WHERE petName=?", (new_petname, old_petname))
                    cursor.execute("UPDATE MedicalRecords SET petName=? WHERE petName=?", (new_petname, old_petname))
        cursor.execute(
            f"UPDATE {table} SET {set_clause} WHERE {pk_column}=?",
            (*new_values, pk_value)
        )
        conn.commit()
        messagebox.showinfo("Success", "Record updated successfully!")
        edit_win.destroy()
        if refresh_callback:
            refresh_callback()

    tk.Button(edit_win, text="Save",  fg="#4695a1", bg="#e6f2f5", font=("Segoe UI", 12, "bold"), command=save_changes).place(x=150, y=40 + len(fields)*40, width=100, height=30)

# ------- START OF APP PAGES -------

class HomeFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg='#e2f5f3')

        # Image
        try:
            image = tk.PhotoImage(file=os.path.join(SCRIPT_DIR, 'assets', 'pup.png'))
            img_label = tk.Label(self, image=image, bg="#fbfbfb")
            self.image = image  # Keep reference
            img_label.place(x=174, y=50)
        except Exception as e:
            print("Image 'pup.png' not found or failed to load:", e)

        intro = tk.Label(self, text="Welcome to Pet Vaccination Tracker System!", font=("Lucida Handwriting", 18, "bold" ), bg="#e2f5f3", fg="#004aad")
        intro.place(x=105, y=155)

        teach = tk.Label(self, text="Start by creating your account. Please fill in your information below.",
                         font=("Georgia", 9, "bold"),bg="#e2f5f3", fg="#004c4c")
        teach.place(x=190, y=215)

        inputframe = tk.Frame(self, height=230, width=490, bg=	"#66b2b2")
        inputframe.place(x=170, y=240)
        # Character limits
        NAME_MAXLEN = 10
        ADDRESS_MAXLEN = 10
        PHONE_MAXLEN = 15

        def limit_entry_length(entry, maxlen):
            def on_write(*args):
                value = entry.get()
                if len(value) > maxlen:
                    entry.delete(maxlen, tk.END)
            entry_var = tk.StringVar()
            entry.config(textvariable=entry_var)
            entry_var.trace_add("write", lambda *a: on_write())
            return entry_var

        # Apply character limits to name and address fields after creation
        # (We will assign the StringVar after the Entry widgets are created below)
        namelbl = tk.Label(inputframe, text="Name", bg="#66b2b2", fg= "#004c4c", font=("Fugaz One", 11))
        namelbl.place(x=30, y=20)
        self.name = tk.Entry(inputframe, width=70)
        self.name.place(x=30, y=44)

        addlbl = tk.Label(inputframe, text="Address", bg="#66b2b2", fg="#004c4c", font=("Fugaz One", 11))
        addlbl.place(x=30, y=70)
        self.address = tk.Entry(inputframe, width=70)
        self.address.place(x=30, y=94)

        nolbl = tk.Label(inputframe, text="Phone Number", bg="#66b2b2", fg="#004c4c", font=("Fugaz One", 11))
        nolbl.place(x=30, y=125)
        def validate_int(P):
            return P.isdigit() or P == ""
        vcmd = self.register(validate_int)
        self.phnumber = tk.Entry(inputframe, width=70, validate="key", validatecommand=(vcmd, '%P'))
        self.phnumber.place(x=30, y=149)

        submit = tk.Button(inputframe, text='Submit', bg="#003780", fg="#d7eeee", font=("Fugaz One", 11), width=10, height=1, relief="raised",
                           command=self.submit_info)
        submit.place(x=170, y=180)

    def submit_info(self):
        name_val = self.name.get()
        address_val = self.address.get()
        phone_val = self.phnumber.get()

        if not name_val or not address_val or not phone_val:
            messagebox.showwarning("Input Error", "Please fill in all fields.")
            return

        # Check if owner already exists
        cursor.execute("SELECT COUNT(*) FROM Owner")
        owner_exists = cursor.fetchone()[0] > 0
        
        if owner_exists:
            # Try to login with existing credentials
            cursor.execute("SELECT name, phone FROM Owner WHERE name = ? AND phone = ?", (name_val, phone_val))
            owner = cursor.fetchone()
            
            if owner:
                # Login successful - update address if needed
                cursor.execute("UPDATE Owner SET address = ? WHERE name = ? AND phone = ?", 
                              (address_val, name_val, phone_val))
                conn.commit()
                messagebox.showinfo("Login Successful", f"Welcome back, {name_val}!")
                self.controller.show_frame(HomeScreenFrame)
            else:
                # Wrong credentials
                messagebox.showerror("Login Failed", "Name or phone number does not match.\nPlease check your credentials.")
        else:
            # First time registration
            cursor.execute("INSERT INTO Owner (name, address, phone) VALUES (?, ?, ?)",
                          (name_val, address_val, phone_val))
            conn.commit()
            messagebox.showinfo("Registration Successful", f"Welcome to the system, {name_val}!")
            self.controller.show_frame(HomeScreenFrame)
# ------- HOME SCREEN -------
class HomeScreenFrame(tk.Frame):
    def __init__(self, parent, controller):
        
        super().__init__(parent)
        self.controller = controller
        self.configure(bg= "white")
        create_bars_and_navbar(self, controller, active="Home")
        
        lbl = tk.Label(self, text="Home", bg="#4695a1", fg="white", font=("Brush Script MT", 24))
        lbl.place(x=15, y=7)
        lbl.picture = tk.PhotoImage(file=os.path.join(SCRIPT_DIR, 'assets', 'paws.png'))  #change pic
        

        
        #-------Start of Welcome Text-------
        lbl2 = tk.Label(self, text="Pet Health & Vaccination Record System ", 
                        font=("Georgia", 15, "bold"), bg="white", fg="#005F5F", justify="center")
        lbl2.place(x=290, y=90)

        insideframe = tk.Frame(self, width=550, height=175, bg="#4599a8", borderwidth=1)
        insideframe.place(x=230, y=145)
        insideframe.pack_propagate(False)
        info_text = """The Pet Health & Vaccination Record System is a desktop application designed to help Pet owners and Veterinarians efficiently manage Pet medical records. It provides a simple and organized way to store important pet information, including the pet's name, breed, age, and owner details."""
        message = tk.Message(insideframe, text=info_text, width=500, font=("Lucida Sans", 11),fg= "#142427", justify="center")
        message.pack(padx=5, pady=17)

        addpet = tk.Button(self, text='Register Pet', font=("Georgia", 9, "bold"),  bg="#66b2b2", fg="white", width=10, height=1, relief="raised", command=self.add_pet)
        addpet.place(x=640, y=275)

        # Footer label at the bottom
        footer = tk.Label(
            self,
            text="Developed by:\nMadeja | Benitez | Dela Pena | Serafin",
            bg="#e6f2f5",
            fg="#4695a1",
            font=("Segoe UI", 14, " bold italic"),
            justify="center"
        )
        footer.pack(side="bottom", pady=10, fill="x")
        footer.config(anchor="center", justify="center")
        
        #------- OWNER'S DETAILS -------
        cursor.execute("SELECT name, address, phone FROM Owner ORDER BY id DESC LIMIT 1")
        owner = cursor.fetchone()
        owner_name = owner[0] if owner else ""
        owner_address = owner[1] if owner else ""
        owner_phone = owner[2] if owner else ""
        
        # Create a sidebar/profile frame
        sidebar = getattr(self, "sidebar", None)
        if sidebar is None:
            # fallback if not set by create_bars_and_navbar
            sidebar = tk.Frame(self, bg="#66b2b2", width=200, height=440)
            sidebar.pack(side="left", fill="y")

        # Custom Edit Profile button with icon and label closer, and hover effect
        def on_leave(e):
            edit_btn.config(bg="#4695a1", fg="#fff")
        def on_enter(e):
            edit_btn.config(bg="#66b2b2", fg="white")

        edit_btn = tk.Button(
            sidebar, text="🖋️ Edit Profile", bg="#4599a8", fg="white", font=("Georgia", 11, "bold"),
            relief="flat", justify="left", anchor="w", command=self.edit_owner_info, padx=5)
        
        edit_btn.pack(anchor="center", padx=9, pady=(15, 10), fill="x")
        edit_btn.bind("<Enter>", on_enter)
        edit_btn.bind("<Leave>", on_leave)

        textlbl = tk.Label(sidebar, text=f"Name:", bg="#b2d8d8", fg="#005F5F",
                        font=("Georgia", 10, "bold"), wraplength=170, justify="left", anchor="w")
        textlbl.pack(fill="x", padx=10, pady=0)
        self.textlbl = textlbl
        namelbl = tk.Label(sidebar, text=f"{owner_name}", bg="white", fg="#4695a1",
                        font=("Georgia", 10, "bold"), wraplength=170, justify="left", anchor="w")
        namelbl.pack(fill="x", padx=13, pady=(0, 10))
        self.namelbl = namelbl

        addlbl = tk.Label(sidebar, text=f"Address:", bg="#b2d8d8", fg="#005F5F",
                        font=("Georgia", 10, "bold"), wraplength=170, justify="left", anchor="w")
        addlbl.pack(fill="x", padx=10, pady=0)
        self.addlbl = addlbl
        addlbl = tk.Label(sidebar, text=f"{owner_address}", bg="white", fg="#4695a1",
                        font=("Georgia", 10, "bold"), wraplength=170, justify="left", anchor="w")
        addlbl.pack(fill="x", padx=13, pady=(0,10))
        self.addlbl = addlbl

        contlbl = tk.Label(sidebar, text=f"Contacts#:", bg="#b2d8d8", fg="#005F5F",
                        font=("Georgia", 10, "bold"), wraplength=170, justify="left", anchor="w")
        contlbl.pack(fill="x", padx=10, pady=0)
        self.contlbl = contlbl
        contlbl = tk.Label(sidebar, text=f"{owner_phone}", bg="white", fg="#4695a1",
                        font=("Georgia", 10, "bold"), wraplength=170, justify="left", anchor="w")
        contlbl.pack(fill="x", padx=13, pady=(0, 10))
        self.contlbl = contlbl

        petnolbl = tk.Label(sidebar, text="Pets:", bg="#b2d8d8", fg="#005F5F", 
                            font=("Georgia", 10, "bold"), anchor="center")
        petnolbl.pack(fill="x", padx=35, pady=0)
        
        # ------- Pet list in sidebar (scrollable) -------
        petlist_container = tk.Frame(sidebar, bg="#b2d8d8")
        petlist_container.pack(fill="both", expand=True, padx=0, pady=(0, 10))

        # Place scrollbar on the left
        petlist_scrollbar = tk.Scrollbar(petlist_container, orient="vertical")
        petlist_scrollbar.pack(side="left", fill="y")

        # Move the canvas creation after the scrollbar so the scrollbar is "at the back"
        petlist_canvas = tk.Canvas(petlist_container, bg="#b2d8d8", highlightthickness=0, width=180, yscrollcommand=petlist_scrollbar.set)
        petlist_canvas.pack(side="left", fill="both", expand=True)

        petlist_scrollbar.config(command=petlist_canvas.yview)

        # Frame na pinaglalagyan ng pet list
        petlist_frame = tk.Frame(petlist_canvas, bg="#b2d8d8")
        petlist_canvas.create_window((0, 0), window=petlist_frame, anchor="center")

        def on_frame_configure(event):
            petlist_canvas.configure(scrollregion=petlist_canvas.bbox("all"))
        petlist_frame.bind("<Configure>", on_frame_configure)
        # Mousewheel support (Windows)
        def _on_mousewheel(event):
            petlist_canvas.yview_scroll(int(-1*(event.delta/120)), "units")      
        petlist_canvas.bind("<Leave>", lambda e: petlist_canvas.unbind_all("<MouseWheel>"))
        petlist_canvas.bind("<Enter>", lambda e: petlist_canvas.bind_all("<MouseWheel>", _on_mousewheel))
       
        cursor.execute("SELECT petName FROM Pets ORDER BY id DESC")
        pets = cursor.fetchall()
        for pet in pets:
            petName = pet[0]
            pet_frame = tk.Frame(petlist_frame, bg="#4695a1", highlightbackground="#5ca7b3", highlightthickness=1)
            pet_frame.pack(fill="x", padx=(15,5), pady=2)
            tk.Label(
                pet_frame, text=petName, font=("Georgia", 9, 'bold'), bg="#e6f2f5", fg="#4695a1",
                anchor="center", wraplength=150, justify="center" 
             ).pack(fill="x", padx=1, pady=1)
        # ------- END of Pet list in sidebar-------

    def populate_vaccine_info(self, name):
        pet_frame = tk.Frame(self.sidebar, bg="#4695a1", highlightbackground="#5ca7b3", highlightthickness=1)
        pet_frame.pack(fill="x", padx=15, pady=2)
        tk.Label(
            pet_frame, text=name, font=("Segoe UI", 10), bg="#4695a1", fg="white",
            anchor="w", wraplength=150, justify="left"
        ).pack(fill="x", padx=5, pady=3)

    def add_pet(self):
        pets_frame = self.controller.frames[PetsFrame]
        open_add_pet_form(self, pets_frame.refresh_pets_and_dropdowns)

    def edit_owner_info(self):
        cursor.execute("SELECT id, name, address, phone FROM Owner ORDER BY id DESC LIMIT 1")
        owner = cursor.fetchone()
        if not owner:
            messagebox.showerror("Error", "No owner found to edit.")
            return
        owner_id, owner_name, owner_address, owner_phone = owner
        top = tk.Toplevel(self)
        top.title("Edit Owner Info")
        top.geometry("400x270")
        top.configure(bg="#4599a8")
        top.resizable(False, False)
        top.iconphoto(False, tk.PhotoImage(file=os.path.join(SCRIPT_DIR, 'assets', '1.png')))

        tk.Label(top, text="Name:", fg="#e2f5f3", bg="#4599a8", font=("Arial", 11, "bold")).place(x=20, y=30)
        name_entry = tk.Entry(top, width=35)
        name_entry.place(x=150, y=25)
        name_entry.insert(0, owner_name)

        tk.Label(top, text="Address:", fg="#e2f5f3",bg="#4599a8", font=("Arial", 11, "bold")).place(x=20, y=80)
        address_entry = tk.Entry(top, width=35)
        address_entry.place(x=150, y=80)
        address_entry.insert(0, owner_address)

        tk.Label(top, text="Phone Number:", fg="#e2f5f3", bg="#4599a8", font=("Arial", 11,  "bold")).place(x=20, y=130)
        def validate_int(P):
            return P.isdigit() or P == ""
        vcmd = top.register(validate_int)
        phone_entry = tk.Entry(top, width=35, validate="key", validatecommand=(vcmd, '%P'))
        phone_entry.place(x=150, y=130)
        phone_entry.insert(0, owner_phone)

        def save_owner():
            new_name = name_entry.get().strip()
            new_address = address_entry.get().strip()
            new_phone = phone_entry.get().strip()
            if not new_name or not new_address or not new_phone:
                messagebox.showwarning("Input Error", "All fields are required.")
                return
            cursor.execute(
                "UPDATE Owner SET name=?, address=?, phone=? WHERE id=?",
                (new_name, new_address, new_phone, owner_id)
            )
            conn.commit()
            messagebox.showinfo("Success", "Owner info updated!")
            top.destroy()
            # Instantly update the labels
            self.namelbl.config(text=f"{new_name} ")
            self.addlbl.config(text=f"{new_address} ")
            self.contlbl.config(text=f"{new_phone} ")
            # Also update the Pets page owner name
            pets_frame = self.controller.frames[PetsFrame]
            pets_frame.update_owner_name()

        tk.Button(top, text="Save", bg="#e2f5f3", fg="#005F5F", font=("Segoe UI", 12, "bold"),
                  command=save_owner).place(x=150, y=190, width=100, height=30)



class PetsFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg="white")
        create_bars_and_navbar(self, controller, active="Pets")

        lbl = tk.Label(self, text="Your Pets", bg="#4695a1", fg="white", font=("Brush Script MT", 24))
        lbl.place(x=15, y=7)

        self.pet_frames = []
        self.create_widgets()

    def create_widgets(self):
        cursor.execute("SELECT name FROM Owner ORDER BY id DESC LIMIT 1")
        owner = cursor.fetchone()
        owner_name = owner[0] if owner else "Owner"

        hi_frame = tk.Frame(self, bg="#66b2b2", padx=25, pady=20)
        hi_frame.place(x=30, y=80, width=290, height=230)

        self.hi_label = tk.Label(hi_frame, text=f"🐾 Hi! {owner_name}", font=("Segoe UI", 18, "bold"),
                                bg="#66b2b2", fg="white", wraplength=250, justify="left")
        self.hi_label.pack(anchor="w")

        desc_label = tk.Label(hi_frame, text="""Manage your pet's medical records in one place and easily track records with others.""",
                                font=("Lucida Sans", 11,), bg="#66b2b2", fg="white", wraplength=240, justify="left")
        desc_label.pack(anchor="w", pady=(10, 0))

    #-------LIST OF PETS-------
        tk.Label(self, text="PETS DASHBOARD", font=("Segoe UI", 19, "bold"), 
                 bg="white", fg="#005F5F").place(x=350, y=70)
        tk.Label(self, text="Manage pet profiles, view records, and more",
                    font=("Segoe UI", 9), bg="white", fg="gray").place(x=350, y=105)

        tk.Button(self, text="+", font=("Arial", 16, "bold"), bg="#278b9a", fg="white",
                    command=self.add_pet).place(x=700, y=80, width=40, height=40)

        # --- START Scrollable area for pets ---
        container = tk.Frame(self)
        container.place(x=330, y=140, width=450, height=320)

        self.pets_canvas = tk.Canvas(container, bg="white")
        self.pets_canvas.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(container, orient="vertical", command=self.pets_canvas.yview)
        scrollbar.pack(side="right", fill="y")

        self.pets_container = tk.Frame(self.pets_canvas, bg="white")
        self.pets_container.bind(
            "<Configure>",
            lambda e: self.pets_canvas.configure(scrollregion=self.pets_canvas.bbox("all"))
        )

        self.pets_canvas.create_window((0, 0), window=self.pets_container, anchor="nw")
        self.pets_canvas.configure(yscrollcommand=scrollbar.set)

        # Mousewheel support (Windows) Pet list
        def _on_mousewheel(event):
            self.pets_canvas.yview_scroll(int(-1*(event.delta/120)), "units")

        self.pets_canvas.bind("<Enter>", lambda e: self.pets_canvas.bind_all("<MouseWheel>", _on_mousewheel))
        self.pets_canvas.bind("<Leave>", lambda e: self.pets_canvas.unbind_all("<MouseWheel>"))
        # END of scrollable area in Pets Page
        
        self.refresh_pets()
        
    def refresh_pets(self):
        for frame in self.pet_frames:
            frame.destroy()
        self.pet_frames = []

        cursor.execute("SELECT id, petName, petType, breed, age, sex FROM Pets")
        all_pets = cursor.fetchall()

        columns = 3

        for idx, pet in enumerate(all_pets):
            pet_id, petName, petType, breed, age, sex = pet
            row = idx // columns
            col = idx % columns

            frame = tk.Frame(self.pets_container, bg="#fff", highlightbackground="#b3e4e4",
                             highlightthickness=2, width=180, height=170)
            frame.grid(row=row, column=col, padx=(7,0), pady=5)
            frame.grid_propagate(False)

            self.pet_frames.append(frame)
            tk.Label(frame, text=petName, font=("Arial", 10, "bold"), bg="#fff", wraplength = 140, justify="center").pack(fill="x", pady=(6, 0))
            tk.Label(frame, text=f"Type: {petType}", font=("Arial", 10, "bold"),  bg="#fff", wraplength=140, justify="center").pack(fill="x")
            tk.Label(frame, text=f"Breed: {breed}",font=("Arial", 10, "bold"),  bg="#fff", wraplength=140, justify="center").pack(fill="x")
            tk.Label(frame, text=f"Age: {age} yrs",font=("Arial", 10, "bold"), bg="#fff") .pack(fill="x")
            tk.Label(frame, text=f"Sex: {sex}",font=("Arial", 10, "bold"), bg="#fff").pack(fill="x")

            btn_frame = tk.Frame(frame, bg="#fff")
            btn_frame.pack(pady=(8, 0))

            tk.Button(
                btn_frame, text="Edit", bg="#4695a1", fg="white", font=("Arial", 9, "bold"), width =6,
                 command=lambda pid=pet_id, n=petName, t=petType, b=breed, a=age, s=sex: edit_record("Pets", "id", pid, [("petName", "Pet Name", n), ("petType", "Pet Type", t), ("breed", "Breed", b), ("age", "Age", a), ("sex", "Sex", s)],
                                self.refresh_pets)).grid(row=0, column=0, padx=3, pady=2)

            tk.Button(
                btn_frame, text="Delete", bg="#ff4d4d", fg="white", font=("Arial", 9, "bold"), width=6,
                command=lambda pid=pet_id: delete_record("Pets", "id", pid, self.refresh_pets, self.controller)
            ).grid(row=0, column=1, padx=3, pady=2)

    def add_pet(self):
        open_add_pet_form(self, self.refresh_pets_and_dropdowns)

    def refresh_pets_and_dropdowns(self):
        """Refresh pets list and update dropdowns in other frames"""
        self.refresh_pets()
        # Update dropdowns in other frames
        if hasattr(self.controller.frames[VaccineFrame], 'update_pet_dropdown'):
            self.controller.frames[VaccineFrame].update_pet_dropdown()
        if hasattr(self.controller.frames[MedicalRecordsFrame], 'update_pet_dropdown'):
            self.controller.frames[MedicalRecordsFrame].update_pet_dropdown()

    def load(self):
        """Load/refresh the pets list and all dropdowns"""
        self.refresh_pets_and_dropdowns()

    def update_owner_name(self):
        cursor.execute("SELECT name FROM Owner ORDER BY id DESC LIMIT 1")
        owner = cursor.fetchone()
        owner_name = owner[0] if owner else "Owner"
        self.hi_label.config(text=f"🐾 Hi! {owner_name}")

class VaccineFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg="#e6f2f5")
        create_bars_and_navbar(self, controller, active="Vaccine")

        lbl = tk.Label(self, text="Vaccine Record", bg="#4695a1", fg="white", font=("Brush Script MT", 24))
        lbl.place(x=15, y=7)

        # Add pet selection dropdown
        tk.Label(self, text="Select Pet:", bg="#e6f2f5", fg="#004c4c", font=("Segoe UI", 11, "bold")).place(x=20, y=55)
        self.pet_var = tk.StringVar()
        self.pet_combo = ttk.Combobox(self, textvariable=self.pet_var, state="readonly", width=25)
        self.pet_combo.place(x=100, y=55)
        self.pet_combo.bind("<<ComboboxSelected>>", self.on_pet_selected)

        # VACCINE RECORDS HEADER
        headers = ["Pet Name", "Vaccine Type", "Vaccine Date", "Lot Number", "Veterinarian"]
       
        header_frame = tk.Frame(self, bg="#e6f2f5")
        header_frame.place(x=20, y=85, width=760, height=35)
        
        #for table
        col_widths = [120, 120, 120, 120, 120]
        for i, text in enumerate(headers):
            col_width = col_widths[i] if i < len(col_widths) else 120
            cell = tk.Frame(header_frame, bg="#4695a1", highlightbackground="#b2d8d8", highlightthickness=1)
            cell.place(x=sum(col_widths[:i]), y=0, width=col_width, height=35)
            tk.Label(cell, text=text, font=("Lucida Sans", 12, "bold"), bg="#4695a1", fg="white").pack(expand=True, fill="both")

        
        tk.Button(self, text="+ Add Vaccine", font=("Segoe UI", 11, "bold"),  bg="#66b2b2", fg="#004c4c" , width=12,  relief="raised" , command=self.add_vaccine_form).place(x=670, y=85)

        # --- SCROLLABLE VACCINE CONTAINER ---
        self.vaccine_frames = []

        container = tk.Frame(self, bg="#e6f2f5")
        container.place(x=0, y=140, width=800, height=355)

        # Create canvas
        self.vaccine_canvas = tk.Canvas(container, bg="#e6f2f5", highlightthickness=0)
        self.vaccine_canvas.pack(side="left", fill="both", expand=True)

        # Add scrollbar
        scrollbar = tk.Scrollbar(container, orient="vertical", command=self.vaccine_canvas.yview)
        scrollbar.pack(side="right", fill="y")

        # Create a frame inside the canvas
        self.vaccine_container = tk.Frame(self.vaccine_canvas, bg="#e6f2f5")
        self.vaccine_canvas.create_window((0, 0), window=self.vaccine_container, anchor="nw")

        # Configure scrolling
        self.vaccine_canvas.configure(yscrollcommand=scrollbar.set)
        self.vaccine_container.bind(
            "<Configure>",
            lambda e: self.vaccine_canvas.configure(scrollregion=self.vaccine_canvas.bbox("all"))
        )

        # Mousewheel support in vaccine records
        def _on_mousewheel(event):
            self.vaccine_canvas.yview_scroll(int(-1*(event.delta/120)), "units")

        self.vaccine_canvas.bind("<Enter>", lambda e: self.vaccine_canvas.bind_all("<MouseWheel>", _on_mousewheel))
        self.vaccine_canvas.bind("<Leave>", lambda e: self.vaccine_canvas.unbind_all("<MouseWheel>"))

        self.refresh_vaccines()
        
        # Initialize pet dropdown
        self.update_pet_dropdown()

    def update_pet_dropdown(self):
        """Update the pet dropdown with current pets"""
        cursor.execute("SELECT petName FROM Pets ORDER BY petName")
        pets = [row[0] for row in cursor.fetchall()]
        pets.insert(0, "Show All Pets")  # Add "Show All" option
        self.pet_combo['values'] = pets
        if pets:
            self.pet_combo.current(0)  # Set to "Show All Pets" by default

    def load(self):
        """Load/refresh the dropdown and data"""
        self.update_pet_dropdown()
        self.refresh_vaccines()

    def on_pet_selected(self, event=None):
        """Handle pet selection from dropdown"""
        self.refresh_vaccines()
    
    def refresh_vaccines(self):
        for frame in self.vaccine_frames:
            frame.destroy()
        self.vaccine_frames = []

        # Get selected pet from dropdown
        selected_pet = self.pet_var.get()
        
        if selected_pet and selected_pet != "Show All Pets":
            # Filter by specific pet
            cursor.execute("SELECT id, petName, vaccType, vaccDate, LotNum, veterinarian FROM VaccineRecords WHERE petName = ? ORDER BY id DESC", (selected_pet,))
        else:
            # Show all records
            cursor.execute("SELECT id, petName, vaccType, vaccDate, LotNum, veterinarian FROM VaccineRecords ORDER BY id DESC")
        
        vaccRec = cursor.fetchall()

        col_widths = [120, 120, 120, 120, 120]

        for idx, record in enumerate(vaccRec):
            record_id = record[0]
            petName = record[1]
            vaccType = record[2]
            vaccDate = record[3]
            lotNum = record[4]
            vetName = record[5]

            row_frame = tk.Frame(self.vaccine_container, bg="white", highlightbackground="gray", highlightthickness=1)
            row_frame.pack(fill="x", padx=20, pady=2)
            
            self.vaccine_frames.append(row_frame)

            fields_data = [
                (petName, 0, "bold"),
                (vaccType, 1, "normal"),
                (vaccDate, 2, "normal"),
                (lotNum, 3, "normal"),
                (vetName, 4, "normal")
            ]
            
            for value, col_idx, font_weight in fields_data:
                row_frame.grid_columnconfigure(col_idx, minsize=col_widths[col_idx], weight=1)

                tk.Label(row_frame, text=value, font=("Segoe UI", 10, font_weight),
                         bg="white", 
                         wraplength=col_widths[col_idx] - 10,
                         anchor="center", justify="center"
                ).grid(row=0, column=col_idx, padx=2, pady=5, sticky="nsew")

            row_frame.grid_columnconfigure(len(col_widths), minsize=70, weight=0)
            row_frame.grid_columnconfigure(len(col_widths) + 1, minsize=70, weight=0)

            tk.Button(
                row_frame, text="Edit", bg="#4695a1", fg="white", font=("Arial", 10), 
                width=4,
                command=lambda rid=record_id, n=petName, vt=vaccType, vd=vaccDate, ln=lotNum, vn=vetName: edit_record(
                    "VaccineRecords", "id", rid,
                    [("petName", "Pet Name", n), ("vaccType", "Vaccine Type", vt), ("vaccDate", "Vaccine Date", vd), ("LotNum", "Lot Number", ln), ("veterinarian", "Veterinarian", vn)],
                    self.refresh_vaccines
                )
            ).grid(row=0, column=len(col_widths), padx=2, pady=2, sticky="e")

            tk.Button(
                row_frame, text="Delete", bg="#ff4d4d", fg="white", font=("Arial", 9),
                height=1, width=7,
                command=lambda rid=record_id: delete_record("VaccineRecords", "id", rid, self.refresh_vaccines, self.controller)
            ).grid(row=0, column=len(col_widths) + 1, padx=2, pady=2, sticky="e")

    def add_vaccine_form(self):

        top = tk.Toplevel(self)
        top.title("Add Vaccine Record")
        top.geometry("430x300")
        top.configure(bg="#4695a1")
        top.resizable(False, False)
        top.iconphoto(False, tk.PhotoImage(file=os.path.join(SCRIPT_DIR, 'assets', '3.png')))

        cursor.execute("SELECT petName FROM Pets")
        pets = [row[0] for row in cursor.fetchall()]
        pet_var = tk.StringVar()
        pet_label = tk.Label(top, text="Pet Name:", bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 11, "bold"))
        pet_label.place(x=10, y=20)
        pet_combo = ttk.Combobox(top, textvariable=pet_var, values=pets, state="readonly", width=27)
        pet_combo.place(x=230, y=20)
        if pets:
            pet_combo.current(0)

        vet_label = tk.Label(top, text="Veterinarian:", bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 11, "bold"))
        vet_label.place(x=10, y=60)
        vet_entry = tk.Entry(top, width=30)
        vet_entry.place(x=230, y=60)

        diag_label = tk.Label(top, text="Vaccine Type:",bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 11, "bold"))
        diag_label.place(x=10, y=100)
        diag_entry = tk.Entry(top, width=30)
        diag_entry.place(x=230, y=100)

        lot_label = tk.Label(top, text="Lot Number:",bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 11, "bold"))
        lot_label.place(x=10, y=140)
        lot_entry = tk.Entry(top, width=30)
        lot_entry.place(x=230, y=140)

        date_label = tk.Label(top, text="Vaccine Date (YYYY-MM-DD):", bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 11, "bold"))
        date_label.place(x=10, y=180)
        date_entry = tk.Entry(top, width=30)
        date_entry.place(x=230, y=180)

        def save_vaccine_record():
            pet_name = pet_var.get().strip()
            vet_name = vet_entry.get().strip()
            vacc_type = diag_entry.get().strip()
            lot_num = lot_entry.get().strip()
            vacc_date = date_entry.get().strip()

            if not pet_name or not vet_name or not vacc_type or not vacc_date:
                messagebox.showwarning("Input Error", "All required fields must be filled.")
                return
            if lot_num and not lot_num.isalnum():
                messagebox.showerror("Input Error", "Lot Number must be alphanumeric if provided.")
                return
            try:
                datetime.datetime.strptime(vacc_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Input Error", "Vaccine Date must be a valid date in YYYY-MM-DD format.")
                return

            cursor.execute(
                "INSERT INTO VaccineRecords (petName, vaccDate, vaccType, LotNum, veterinarian) VALUES (?, ?, ?, ?, ?)",
                (pet_name, vacc_date, vacc_type, lot_num if lot_num else None, vet_name)
            )
            conn.commit()
            messagebox.showinfo("Success", "Vaccine record added!")
            top.destroy()
            self.update_pet_dropdown()  # Update dropdown in case new pet was added
            self.refresh_vaccines()

        savebtn = tk.Button(top, text="Save", fg="#4695a1", bg="#e6f2f5", font=("Segoe UI", 12, "bold"), command=save_vaccine_record)
        savebtn.place(x=150, y=230, width=100, height=30)

class MedicalRecordsFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg="#e6f2f5")
        create_bars_and_navbar(self, controller, active="Medical Records")

        lbl = tk.Label(self, text="Medical Records", bg="#4695a1", fg="white", font=("Brush Script MT", 24))
        lbl.place(x=15, y=7)

        # Add pet selection dropdown
        tk.Label(self, text="Select Pet:", bg="#e6f2f5", fg="#004c4c", font=("Segoe UI", 11, "bold")).place(x=20, y=55)
        self.pet_var = tk.StringVar()
        self.pet_combo = ttk.Combobox(self, textvariable=self.pet_var, state="readonly", width=25)
        self.pet_combo.place(x=100, y=55)
        self.pet_combo.bind("<<ComboboxSelected>>", self.on_pet_selected)

        headers = ["Pet", "Record Date", "Diagnosis", "Treatment", "Veterinarian"]
        header_frame = tk.Frame(self, bg="#e6f2f5")
        header_frame.place(x=20, y=85, width=760, height=35)

        col_widths = [120, 120, 120, 120, 120]
        for i, text in enumerate(headers):
            col_width = col_widths[i] if i < len(col_widths) else 120
            cell = tk.Frame(header_frame, bg="#4695a1", highlightbackground="#b2d8d8", highlightthickness=1)
            cell.place(x=sum(col_widths[:i]), y=0, width=col_width, height=35)
            tk.Label(cell, text=text, font=("Lucida Sans", 12, "bold"), bg="#4695a1", fg="white").pack(expand=True, fill="both")

        tk.Button(self, text="+ Add Record", font=("Segoe UI", 11, "bold"),  bg="#66b2b2", fg="#004c4c" , width=12,  relief="raised"
                  , command=self.add_medical_record_form).place(x=670, y=85)

        # --- SCROLLABLE MEDICAL CONTAINER ---
        self.medical_frames = []

        container = tk.Frame(self, bg="#e6f2f5")
        container.place(x=0, y=140, width=800, height=355)

        self.medical_canvas = tk.Canvas(container, bg="#e6f2f5", highlightthickness=0)
        self.medical_canvas.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(container, orient="vertical", command=self.medical_canvas.yview)
        scrollbar.pack(side="right", fill="y")

        self.medical_container = tk.Frame(self.medical_canvas, bg="#e6f2f5")
        self.medical_canvas.create_window((0, 0), window=self.medical_container, anchor="nw")

        self.medical_canvas.configure(yscrollcommand=scrollbar.set)
        self.medical_container.bind(
            "<Configure>",
            lambda e: self.medical_canvas.configure(scrollregion=self.medical_canvas.bbox("all"))
        )

        # Mousewheel support (Windows) Medical records
        def _on_mousewheel(event):
            self.medical_canvas.yview_scroll(int(-1*(event.delta/120)), "units")

        self.medical_canvas.bind("<Enter>", lambda e: self.medical_canvas.bind_all("<MouseWheel>", _on_mousewheel))
        self.medical_canvas.bind("<Leave>", lambda e: self.medical_canvas.unbind_all("<MouseWheel>"))
        # -------End of Scrollable part  in Medical Records
        self.refresh_medical_records()
        
        # Initialize pet dropdown
        self.update_pet_dropdown()

    def update_pet_dropdown(self):
        """Update the pet dropdown with current pets"""
        cursor.execute("SELECT petName FROM Pets ORDER BY petName")
        pets = [row[0] for row in cursor.fetchall()]
        pets.insert(0, "Show All Pets")  # Add "Show All" option
        self.pet_combo['values'] = pets
        if pets:
            self.pet_combo.current(0)  # Set to "Show All Pets" by default

    def load(self):
        """Load/refresh the dropdown and data"""
        self.update_pet_dropdown()
        self.refresh_medical_records()

    def on_pet_selected(self, event=None):
        """Handle pet selection from dropdown"""
        self.refresh_medical_records()

    def refresh_medical_records(self):
        for frame in self.medical_frames:
            frame.destroy()
        self.medical_frames = []

        col_widths = [120, 120, 120, 120, 120]
        
        # Get selected pet from dropdown
        selected_pet = self.pet_var.get()
        
        if selected_pet and selected_pet != "Show All Pets":
            # Filter by specific pet
            cursor.execute("SELECT id, petName, recordDate, diagnosis, treatment, veterinarian FROM MedicalRecords WHERE petName = ? ORDER BY id DESC", (selected_pet,))
        else:
            # Show all records
            cursor.execute("SELECT id, petName, recordDate, diagnosis, treatment, veterinarian FROM MedicalRecords ORDER BY id DESC")
        
        medRec = cursor.fetchall()

        for idx, record in enumerate(medRec):
            record_id = record[0]
            petName = record[1]
            recordDate = record[2]
            diagnosis = record[3]
            treatment = record[4]
            vetName = record[5]

            row_frame = tk.Frame(self.medical_container, bg="white", highlightbackground="gray", highlightthickness=1)
            row_frame.pack(fill="x", padx=20, pady=2)
            self.medical_frames.append(row_frame)

            fields_data = [
                (petName, 0, "bold"),
                (recordDate, 1, "normal"),
                (diagnosis, 2, "normal"),
                (treatment, 3, "normal"),
                (vetName, 4, "normal")
            ]

            for value, col_idx, font_weight in fields_data:
                row_frame.grid_columnconfigure(col_idx, minsize=col_widths[col_idx], weight=1)
                tk.Label(row_frame, text=value, font=("Segoe UI", 10, font_weight),
                         bg="white",
                         wraplength=col_widths[col_idx] - 10,
                         anchor="center", justify="center"
                ).grid(row=0, column=col_idx, padx=2, pady=5, sticky="nsew")

            row_frame.grid_columnconfigure(len(col_widths), minsize=70, weight=0)
            row_frame.grid_columnconfigure(len(col_widths) + 1, minsize=70, weight=0)

            tk.Button(
                row_frame, text="Edit", bg="#4695a1", fg="white", font=("Arial", 10),
                 width=4,
                command=lambda rid=record_id, n=petName, rd=recordDate, d=diagnosis, t=treatment, vn=vetName: edit_record(
                    "MedicalRecords", "id", rid,
                    [("petName", "Pet Name", n), ("recordDate", "Record Date", rd), ("diagnosis", "Diagnosis", d), ("treatment", "Treatment", t), ("veterinarian", "Veterinarian", vn)],
                    self.refresh_medical_records
                )
            ).grid(row=0, column=len(col_widths), padx=2, pady=2, sticky="e")

            tk.Button(
                row_frame, text="Delete", bg="#ff4d4d", fg="white", font=("Arial", 9), 
                height=1, width=7,
                command=lambda rid=record_id: delete_record("MedicalRecords", "id", rid, self.refresh_medical_records, self.controller)
            ).grid(row=0, column=len(col_widths) + 1, padx=2, pady=2, sticky="e")

    def add_medical_record_form(self):

        top = tk.Toplevel(self)
        top.title("Add Medical Record")
        top.geometry("430x300")
        top.configure( bg="#4695a1")
        top.resizable(False, False)
        top.iconphoto(False, tk.PhotoImage(file=os.path.join(SCRIPT_DIR, 'assets', '4.png')))

        cursor.execute("SELECT petName FROM Pets")
        pets = [row[0] for row in cursor.fetchall()]
        pet_var = tk.StringVar()
        pet_label = tk.Label(top, text="Pet Name:", bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 11, "bold"))
        pet_label.place(x=10, y=20)
        pet_combo = ttk.Combobox(top, textvariable=pet_var, values=pets, state="readonly", width=27)
        pet_combo.place(x=230, y=20)
        if pets:
            pet_combo.current(0)

        vet_label = tk.Label(top, text="Veterinarian:", bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 11, "bold"))
        vet_label.place(x=10, y=60)
        vet_entry = tk.Entry(top, width=30)
        vet_entry.place(x=230, y=60)

        diag_label = tk.Label(top, text="Diagnosis:", bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 11, "bold"))
        diag_label.place(x=10, y=100)
        diag_entry = tk.Entry(top, width=30)
        diag_entry.place(x=230, y=100)

        treat_label = tk.Label(top, text="Treatment:", bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 11, "bold"))
        treat_label.place(x=10, y=140)
        treat_entry = tk.Entry(top, width=30)
        treat_entry.place(x=230, y=140)

        date_label = tk.Label(top, text="Record Date (YYYY-MM-DD):", bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 11, "bold"))
        date_label.place(x=10, y=180)
        date_entry = tk.Entry(top, width=30)
        date_entry.place(x=230, y=180)

        def save_medical_record():
            pet_name = pet_var.get().strip()
            vet_name = vet_entry.get().strip()
            diagnosis = diag_entry.get().strip()
            treatment = treat_entry.get().strip()
            record_date = date_entry.get().strip()

            if not pet_name or not vet_name or not diagnosis or not treatment or not record_date:
                messagebox.showwarning("Input Error", "All fields are required.")
                return
            try:
                datetime.datetime.strptime(record_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Input Error", "Record Date must be a valid date in YYYY-MM-DD format.")
                return

            cursor.execute(
                "INSERT INTO MedicalRecords (petName, recordDate, diagnosis, treatment, veterinarian) VALUES (?, ?, ?, ?, ?)",
                (pet_name, record_date, diagnosis, treatment, vet_name)
            )
            conn.commit()
            messagebox.showinfo("Success", "Medical record added!")
            top.destroy()
            self.update_pet_dropdown()  # Update dropdown in case new pet was added
            self.refresh_medical_records()

        savebtn = tk.Button(top, text="Save", fg="#4695a1", bg="#e6f2f5", font=("Segoe UI", 12, "bold"), command=save_medical_record)
        savebtn.place(x=150, y=230, width=100, height=30)

# --- Add this function after the imports and before the classes ---
def open_add_pet_form(parent, refresh_callback):

    top = tk.Toplevel(parent)
    top.title("Add Pet")
    top.geometry("360x290")
    top.configure(bg="#4695a1")
    top.resizable(False, False)
    top.iconphoto(False, tk.PhotoImage(file=os.path.join(SCRIPT_DIR, 'assets', '2.png')))

    tk.Label(top, text="Pet Name:",bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 12, "bold")).place(x=20, y=20)
    pet_name_entry = tk.Entry(top, width=30)
    pet_name_entry.place(x=150, y=20)

    tk.Label(top, text="Pet Type:", bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 12, "bold")).place(x=20, y=60)
    pet_type_var = tk.StringVar(value="Dog")
    pet_type_dropdown = ttk.Combobox(top, textvariable=pet_type_var, values=["Dog", "Cat", "Bird", "Snake", "Other"], state="readonly", width=28)
    pet_type_dropdown.place(x=150, y=60)

    tk.Label(top, text="Breed:", bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 12, "bold")).place(x=20, y=100)
    breed_entry = tk.Entry(top, width=30)
    breed_entry.place(x=150, y=100)

    tk.Label(top, text="Age (in years):", bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 12, "bold")).place(x=20, y=140)
    age_entry = tk.Entry(top, width=30)
    age_entry.place(x=150, y=140)

    tk.Label(top, text="Sex:", bg="#4695a1", fg="#e6f2f5", font=("Segoe UI", 12, "bold")).place(x=20, y=180)
    sex_var = tk.StringVar(value="Female")
    sex_dropdown = ttk.Combobox(top, textvariable=sex_var, values=["Female", "Male"], state="readonly", width=28)
    sex_dropdown.place(x=150, y=180)

    def save_pet():
        pet_name = pet_name_entry.get()
        pet_type = pet_type_var.get()
        breed = breed_entry.get()
        age = age_entry.get()
        pet_sex = sex_var.get()

        if not pet_name or not pet_type or not age or not pet_sex:
            messagebox.showwarning("Input Error", "Please fill in all required fields.")
            return
        try:
            age_int = int(age)
        except ValueError:
            messagebox.showwarning("Input Error", "Age must be a number.")
            return

        cursor.execute("INSERT INTO Pets (petName, petType, breed, age, sex) VALUES (?, ?, ?, ?, ?)",
                        (pet_name, pet_type, breed if breed else None, age_int, pet_sex))
        conn.commit()
        top.destroy()
        if refresh_callback:
            refresh_callback()

    tk.Button(top, text="Add Pet", fg="#4695a1", bg="#e6f2f5", font=("Segoe UI", 12, "bold"),
              command=save_pet).place(x=150, y=220, width=100, height=30)

if __name__ == "__main__":
    app = PetVaccinationTracker()
    app.mainloop()