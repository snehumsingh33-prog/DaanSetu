import os
import secrets
import sqlite3
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "daansetu.db")
IMAGE_DIR = os.path.join(BASE_DIR, "images")
CATEGORIES = (
    "Books & Education",
    "Clothes & Wearables",
    "Electronics & Tech",
    "Furniture & Home",
    "Kids & Toys",
    "Medical & Care",
    "Other",
)
CONDITIONS = ("Like New", "Gently Used", "Good", "Needs Repair")

os.makedirs(IMAGE_DIR, exist_ok=True)


def connect_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with connect_db() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS donations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_name TEXT NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                condition TEXT NOT NULL,
                city TEXT NOT NULL,
                area TEXT NOT NULL,
                whatsapp TEXT NOT NULL,
                image_path TEXT,
                status TEXT NOT NULL DEFAULT 'approved',
                created_at TEXT NOT NULL
            )
            """
        )
        db.execute("DROP TABLE IF EXISTS admin")
        count = db.execute("SELECT COUNT(*) FROM donations").fetchone()[0]
        if count == 0:
            demo = (
                ("NCERT Class 10 & 11 Textbooks", "Science and Mathematics textbook set.", "Books & Education",
                 "Like New", "Pune", "Kothrud", "+919876543210"),
                ("Wooden Study Desk", "Sturdy wooden desk with a drawer.", "Furniture & Home",
                 "Gently Used", "Mumbai", "Andheri West", "+919812345678"),
                ("Winter Blankets", "Freshly washed warm blankets.", "Clothes & Wearables",
                 "Good", "Delhi NCR", "Rohini", "+919823456789"),
            )
            db.executemany(
                """
                INSERT INTO donations
                (item_name, description, category, condition, city, area, whatsapp,
                 status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'approved', ?)
                """,
                [(*row, datetime.now().isoformat(timespec="seconds")) for row in demo],
            )


class DaanSetuApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DaanSetu - My Donations")
        self.geometry("1180x720")
        self.minsize(900, 620)
        self.configure(bg="#f5f7f6")

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground="#173f35")
        style.configure("Heading.TLabel", font=("Segoe UI", 12, "bold"), foreground="#173f35")
        style.configure("Treeview", rowheight=30, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

        header = ttk.Frame(self, padding=(18, 12))
        header.pack(fill="x")
        ttk.Label(header, text="DaanSetu", style="Title.TLabel").pack(side="left")
        ttk.Label(header, text="My Donations", foreground="#6c7a75").pack(side="left", padx=12, pady=(7, 0))

        toolbar = ttk.Frame(self, padding=(18, 8))
        toolbar.pack(fill="x")
        ttk.Button(toolbar, text="+ Add Donation", command=self.open_add_dialog).pack(side="left")
        ttk.Button(toolbar, text="Edit", command=self.open_edit_dialog).pack(side="left", padx=6)
        ttk.Button(toolbar, text="Delete", command=self.delete_selected).pack(side="left")

        ttk.Label(toolbar, text="Search").pack(side="left", padx=(20, 6))
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=24)
        search_entry.pack(side="left")
        search_entry.bind("<KeyRelease>", lambda _event: self.refresh())

        ttk.Label(toolbar, text="Category").pack(side="left", padx=(12, 6))
        self.category_var = tk.StringVar(value="All")
        category = ttk.Combobox(
            toolbar,
            textvariable=self.category_var,
            values=("All",) + CATEGORIES,
            state="readonly",
            width=20,
        )
        category.pack(side="left")
        category.bind("<<ComboboxSelected>>", lambda _event: self.refresh())

        ttk.Button(toolbar, text="Refresh", command=self.refresh).pack(side="right")

        main = ttk.Panedwindow(self, orient="horizontal")
        main.pack(fill="both", expand=True, padx=18, pady=(8, 18))

        left = ttk.Frame(main)
        right = ttk.Frame(main, padding=12)
        main.add(left, weight=3)
        main.add(right, weight=2)

        columns = ("id", "item", "category", "condition", "city")
        self.tree = ttk.Treeview(left, columns=columns, show="headings", selectmode="browse")
        headings = {
            "id": "ID",
            "item": "Item",
            "category": "Category",
            "condition": "Condition",
            "city": "City",
        }
        widths = {"id": 45, "item": 250, "category": 145, "condition": 110, "city": 110}
        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(column, width=widths[column], anchor="w", stretch=True)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(left, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", lambda _event: self.show_selected())
        self.tree.bind("<Double-1>", lambda _event: self.open_edit_dialog())

        ttk.Label(right, text="Selected Donation", style="Heading.TLabel").pack(anchor="w")
        self.detail_title = ttk.Label(right, text="Select an item", font=("Segoe UI", 13, "bold"))
        self.detail_title.pack(anchor="w", pady=(10, 4))
        self.detail_meta = ttk.Label(right, text="", foreground="#718078", wraplength=320)
        self.detail_meta.pack(anchor="w", pady=(0, 8))
        self.detail_description = tk.Text(right, height=5, wrap="word", relief="flat", bg="#ffffff")
        self.detail_description.pack(fill="x", pady=(0, 8))
        self.detail_description.configure(state="disabled")
        self.detail_whatsapp = ttk.Label(right, text="", wraplength=320)
        self.detail_whatsapp.pack(anchor="w", pady=(0, 8))

        self.image_frame = tk.Frame(right, bg="#e9efec", height=260)
        self.image_frame.pack(fill="both", expand=True)
        self.image_frame.pack_propagate(False)
        self.image_label = tk.Label(
            self.image_frame,
            text="No image",
            bg="#e9efec",
            fg="#718078",
        )
        self.image_label.place(relx=0.5, rely=0.5, anchor="center")
        self.preview_image = None

        self.refresh()

    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        search = self.search_var.get().strip().lower()
        category = self.category_var.get()
        sql = "SELECT * FROM donations WHERE 1=1"
        params = []
        if category != "All":
            sql += " AND category = ?"
            params.append(category)
        sql += " ORDER BY created_at DESC"

        with connect_db() as db:
            rows = db.execute(sql, params).fetchall()

        if search:
            rows = [
                row for row in rows
                if search in " ".join((
                    row["item_name"],
                    row["description"],
                    row["category"],
                    row["condition"],
                    row["city"],
                    row["area"] or "",
                )).lower()
            ]

        for row in rows:
            self.tree.insert(
                "",
                "end",
                iid=str(row["id"]),
                values=(row["id"], row["item_name"], row["category"], row["condition"], row["city"]),
            )

        if rows:
            self.tree.selection_set(str(rows[0]["id"]))
            self.tree.focus(str(rows[0]["id"]))
            self.tree.see(str(rows[0]["id"]))
            self.show_selected()
        else:
            self.clear_details()

    def clear_details(self):
        self.detail_title.configure(text="No matching item")
        self.detail_meta.configure(text="")
        self.detail_description.configure(state="normal")
        self.detail_description.delete("1.0", "end")
        self.detail_description.configure(state="disabled")
        self.detail_whatsapp.configure(text="")
        self.preview_image = None
        self.image_label.configure(image="", text="No image")

    def selected_id(self):
        selected = self.tree.selection()
        return int(selected[0]) if selected else None

    def show_selected(self):
        donation_id = self.selected_id()
        if donation_id is None:
            self.clear_details()
            return
        with connect_db() as db:
            row = db.execute("SELECT * FROM donations WHERE id = ?", (donation_id,)).fetchone()
        if not row:
            self.clear_details()
            return

        self.detail_title.configure(text=row["item_name"])
        self.detail_meta.configure(
            text=f"{row['category']} | {row['condition']} | {row['city']}"
            + (f" | {row['area']}" if row["area"] else "")
        )
        self.detail_description.configure(state="normal")
        self.detail_description.delete("1.0", "end")
        self.detail_description.insert("1.0", row["description"])
        self.detail_description.configure(state="disabled")
        self.detail_whatsapp.configure(text=f"WhatsApp: {row['whatsapp']}")
        self.load_preview(row["image_path"])

    def load_preview(self, image_path):
        self.preview_image = None
        self.image_label.configure(image="", text="No image")
        if not image_path or not os.path.exists(image_path):
            return
        try:
            image = Image.open(image_path)
            image.thumbnail((420, 250), Image.Resampling.LANCZOS)
            self.preview_image = ImageTk.PhotoImage(image)
            self.image_label.configure(image=self.preview_image, text="")
        except Exception:
            self.image_label.configure(text="Could not load image")

    def open_add_dialog(self):
        self.open_edit_dialog(None, force_add=True)

    def open_edit_dialog(self, donation_id=None, force_add=False):
        if donation_id is None and not force_add:
            donation_id = self.selected_id()
            if donation_id is None:
                messagebox.showwarning("No Selection", "Please select a donation first.")
                return

        if donation_id is not None:
            with connect_db() as db:
                row = db.execute("SELECT * FROM donations WHERE id = ?", (donation_id,)).fetchone()
            if not row:
                messagebox.showwarning("Not Found", "Please select a donation first.")
                return
        else:
            row = None

        dialog = tk.Toplevel(self)
        dialog.title("Edit Donation" if row else "Add Donation")
        dialog.geometry("620x650")
        dialog.minsize(580, 600)
        dialog.transient(self)
        dialog.grab_set()

        form = ttk.Frame(dialog, padding=16)
        form.pack(fill="both", expand=True)

        values = {
            "item_name": tk.StringVar(value=row["item_name"] if row else ""),
            "category": tk.StringVar(value=row["category"] if row else CATEGORIES[0]),
            "condition": tk.StringVar(value=row["condition"] if row else CONDITIONS[1]),
            "city": tk.StringVar(value=row["city"] if row else ""),
            "area": tk.StringVar(value=row["area"] if row else ""),
            "whatsapp": tk.StringVar(value=row["whatsapp"] if row else ""),
        }

        fields = (
            ("Item Name", "item_name"),
            ("City", "city"),
            ("Area", "area"),
            ("WhatsApp", "whatsapp"),
        )
        for index, (label, key) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=index, column=0, sticky="w", pady=6)
            ttk.Entry(form, textvariable=values[key], width=38).grid(row=index, column=1, sticky="ew", pady=6)

        ttk.Label(form, text="Category").grid(row=4, column=0, sticky="w", pady=6)
        ttk.Combobox(form, textvariable=values["category"], values=CATEGORIES, state="readonly", width=36).grid(
            row=4, column=1, sticky="ew", pady=6
        )
        ttk.Label(form, text="Condition").grid(row=5, column=0, sticky="w", pady=6)
        ttk.Combobox(form, textvariable=values["condition"], values=CONDITIONS, state="readonly", width=36).grid(
            row=5, column=1, sticky="ew", pady=6
        )
        ttk.Label(form, text="Description").grid(row=6, column=0, sticky="nw", pady=6)
        description = tk.Text(form, width=38, height=5, wrap="word")
        description.grid(row=6, column=1, sticky="ew", pady=6)
        if row:
            description.insert("1.0", row["description"])

        form.columnconfigure(1, weight=1)
        selected_image = {"path": row["image_path"] if row else None}

        image_preview_frame = tk.Frame(form, bg="#edf2ef", height=180)
        image_preview_frame.grid(row=7, column=0, columnspan=2, sticky="nsew", pady=8)
        image_preview_frame.grid_propagate(False)
        dialog_preview = tk.Label(image_preview_frame, text="No image", bg="#edf2ef", fg="#718078")
        dialog_preview.place(relx=0.5, rely=0.5, anchor="center")
        dialog_preview_image = {"image": None}

        def load_dialog_preview(path):
            if not path or not os.path.exists(path):
                dialog_preview_image["image"] = None
                dialog_preview.configure(image="", text="No image")
                return
            try:
                image = Image.open(path)
                image.thumbnail((380, 170), Image.Resampling.LANCZOS)
                dialog_preview_image["image"] = ImageTk.PhotoImage(image)
                dialog_preview.configure(image=dialog_preview_image["image"], text="")
            except Exception:
                dialog_preview.configure(text="Could not load image")

        load_dialog_preview(selected_image["path"])

        def choose_image():
            path = filedialog.askopenfilename(
                parent=dialog,
                title="Choose item image",
                filetypes=(("Images", "*.jpg *.jpeg *.png *.webp"), ("All files", "*.*")),
            )
            if not path:
                return
            try:
                with Image.open(path) as image:
                    image.verify()
            except Exception:
                messagebox.showerror("Invalid Image", "Please choose a valid JPG, PNG, or WebP image.", parent=dialog)
                return
            selected_image["path"] = path
            load_dialog_preview(path)

        ttk.Button(form, text="Choose Image", command=choose_image).grid(row=8, column=0, sticky="w", pady=6)

        def save():
            item_name = values["item_name"].get().strip()
            city = values["city"].get().strip()
            whatsapp = values["whatsapp"].get().strip()
            item_description = description.get("1.0", "end").strip()
            if not all((item_name, item_description, city, whatsapp)):
                messagebox.showwarning(
                    "Missing Details",
                    "Item name, description, city, and WhatsApp are required.",
                    parent=dialog,
                )
                return

            image_path = selected_image["path"]
            if image_path and image_path != (row["image_path"] if row else None):
                extension = os.path.splitext(image_path)[1].lower()
                if extension not in (".jpg", ".jpeg", ".png", ".webp"):
                    messagebox.showerror("Invalid Image", "Please choose JPG, PNG, or WebP.", parent=dialog)
                    return
                try:
                    filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{secrets.token_hex(4)}{extension}"
                    destination = os.path.join(IMAGE_DIR, filename)
                    with Image.open(image_path) as image:
                        image.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
                        if image.mode in ("RGBA", "P"):
                            image = image.convert("RGB")
                        image.save(destination, quality=85)
                    image_path = destination
                except Exception as error:
                    messagebox.showerror("Image Error", str(error), parent=dialog)
                    return

            with connect_db() as db:
                if row:
                    db.execute(
                        """
                        UPDATE donations
                        SET item_name=?, description=?, category=?, condition=?,
                            city=?, area=?, whatsapp=?, image_path=?, status='approved'
                        WHERE id=?
                        """,
                        (
                            item_name,
                            item_description,
                            values["category"].get(),
                            values["condition"].get(),
                            city,
                            values["area"].get().strip(),
                            whatsapp,
                            image_path,
                            row["id"],
                        ),
                    )
                else:
                    db.execute(
                        """
                        INSERT INTO donations
                        (item_name, description, category, condition, city, area,
                         whatsapp, image_path, status, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'approved', ?)
                        """,
                        (
                            item_name,
                            item_description,
                            values["category"].get(),
                            values["condition"].get(),
                            city,
                            values["area"].get().strip(),
                            whatsapp,
                            image_path,
                            datetime.now().isoformat(timespec="seconds"),
                        ),
                    )

            dialog.destroy()
            self.refresh()

        ttk.Button(form, text="Save", command=save).grid(row=8, column=1, sticky="e", pady=6)

    def delete_selected(self):
        donation_id = self.selected_id()
        if donation_id is None:
            messagebox.showwarning("No Selection", "Please select a donation first.")
            return
        if not messagebox.askyesno("Delete Donation", "Delete this donation permanently?"):
            return
        with connect_db() as db:
            row = db.execute("SELECT image_path FROM donations WHERE id=?", (donation_id,)).fetchone()
            db.execute("DELETE FROM donations WHERE id=?", (donation_id,))
            if row and row["image_path"] and os.path.exists(row["image_path"]):
                os.remove(row["image_path"])
        self.refresh()


if __name__ == "__main__":
    initialize_database()
    app = DaanSetuApp()
    app.mainloop()
