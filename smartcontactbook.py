import json
import os
import tkinter as tk
from tkinter import messagebox, filedialog

DATA_FILE = "contacts.json"

class ContactBook:
    def __init__(self):
        self.contacts = []
        self.name_map = {}

    def add_contact(self, name, phone, email, favorite=False):
        if name in self.name_map:
            raise ValueError("Contact with this name already exists.")
        contact = {"name": name, "phone": phone, "email": email, "favorite": favorite}
        self.contacts.append(contact)
        self.name_map[name] = len(self.contacts) - 1

    def delete_contact(self, name):
        if name not in self.name_map:
            raise ValueError("Contact not found.")
        idx = self.name_map.pop(name)
        self.contacts.pop(idx)
        self.name_map = {c["name"]: i for i, c in enumerate(self.contacts)}

    def update_contact(self, old_name, new_name, phone, email, favorite):
        if old_name not in self.name_map:
            raise ValueError("Contact not found.")
        idx = self.name_map[old_name]
        self.contacts[idx] = {
            "name": new_name,
            "phone": phone,
            "email": email,
            "favorite": favorite,
        }
        self.name_map = {c["name"]: i for i, c in enumerate(self.contacts)}

    def search_contacts(self, query):
        return [
            c
            for c in self.contacts
            if query.lower() in c["name"].lower()
            or query.lower() in c["phone"].lower()
            or query.lower() in c["email"].lower()
        ]

    def toggle_favorite(self, name):
        if name not in self.name_map:
            raise ValueError("Contact not found.")
        idx = self.name_map[name]
        self.contacts[idx]["favorite"] = not self.contacts[idx]["favorite"]

    def get_all(self):
        return self.contacts

    def save_to_file(self, filename=DATA_FILE):
        with open(filename, "w") as f:
            json.dump(self.contacts, f, indent=4)

    def load_from_file(self, filename=DATA_FILE):
        if os.path.exists(filename):
            with open(filename, "r") as f:
                self.contacts = json.load(f)
                self.name_map = {c["name"]: i for i, c in enumerate(self.contacts)}

class App:
    def __init__(self, root):
        self.book = ContactBook()
        self.book.load_from_file()

        self.filtered_indices = list(range(len(self.book.get_all())))
        self.sort_ascending = True
        self.showing_favorites = False

        self.root = root
        self.root.title("Contact Book")

        top = tk.Frame(root, padx=10, pady=5)
        top.pack(fill=tk.X)
        tk.Label(top, text="Search:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(top, textvariable=self.search_var)
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        search_entry.bind("<KeyRelease>", self.on_search)

        middle = tk.Frame(root, padx=10, pady=5)
        middle.pack(fill=tk.BOTH, expand=True)
        self.listbox = tk.Listbox(middle, height=10)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.listbox.bind("<<ListboxSelect>>", self.on_select)

        scrollbar = tk.Scrollbar(middle)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.listbox.yview)

        details = tk.Frame(root, padx=10, pady=5)
        details.pack(fill=tk.X)
        self.name_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.favorite_var = tk.BooleanVar()

        tk.Label(details, text="Name:").grid(row=0, column=0, sticky="w")
        tk.Entry(details, textvariable=self.name_var).grid(row=0, column=1, sticky="ew")
        tk.Label(details, text="Phone:").grid(row=1, column=0, sticky="w")
        tk.Entry(details, textvariable=self.phone_var).grid(row=1, column=1, sticky="ew")
        tk.Label(details, text="Email:").grid(row=2, column=0, sticky="w")
        tk.Entry(details, textvariable=self.email_var).grid(row=2, column=1, sticky="ew")
        tk.Checkbutton(details, text="Favorite", variable=self.favorite_var).grid(row=3, column=1, sticky="w")
        details.columnconfigure(1, weight=1)

        actions = tk.Frame(root, padx=10, pady=8)
        actions.pack(fill=tk.X)
        tk.Button(actions, text="Add / Update", command=self.add_or_update).pack(side=tk.LEFT, padx=5)
        tk.Button(actions, text="Delete", command=self.delete_contact).pack(side=tk.LEFT, padx=5)
        tk.Button(actions, text="Toggle Favorite", command=self.toggle_favorite).pack(side=tk.LEFT, padx=5)
        tk.Button(actions, text="Show Favorites", command=self.show_favorites).pack(side=tk.LEFT, padx=5)
        tk.Button(actions, text="Sort by Name ↑↓", command=self.sort_by_name).pack(side=tk.LEFT, padx=5)

        bottom = tk.Frame(root, padx=10, pady=8)
        bottom.pack(side=tk.BOTTOM, fill=tk.X)
        tk.Button(bottom, text="Import CSV", command=self.import_csv).pack(side=tk.LEFT, padx=6)
        tk.Button(bottom, text="Export CSV", command=self.export_csv).pack(side=tk.LEFT, padx=6)
        tk.Button(bottom, text="Quit", command=root.quit).pack(side=tk.RIGHT, padx=6)

        self.populate()

    def populate(self):
        self.listbox.delete(0, tk.END)
        contacts = self.book.get_all()
        self.filtered_indices = list(range(len(contacts)))
        for c in contacts:
            mark = "★ " if c["favorite"] else ""
            self.listbox.insert(tk.END, f"{mark}{c['name']}")

    def populate_listbox_with_indices(self, indices):
        self.listbox.delete(0, tk.END)
        contacts = self.book.get_all()
        for i in indices:
            c = contacts[i]
            mark = "★ " if c["favorite"] else ""
            self.listbox.insert(tk.END, f"{mark}{c['name']}")

    def on_search(self, event=None):
        query = self.search_var.get().strip()
        contacts = self.book.get_all()
        if not query:
            self.filtered_indices = list(range(len(contacts)))
        else:
            self.filtered_indices = [
                i
                for i, c in enumerate(contacts)
                if query.lower() in c["name"].lower()
                or query.lower() in c["phone"].lower()
                or query.lower() in c["email"].lower()
            ]
        self.populate_listbox_with_indices(self.filtered_indices)

    def on_select(self, event=None):
        if not self.listbox.curselection():
            return
        idx = self.filtered_indices[self.listbox.curselection()[0]]
        c = self.book.get_all()[idx]
        self.name_var.set(c["name"])
        self.phone_var.set(c["phone"])
        self.email_var.set(c["email"])
        self.favorite_var.set(c["favorite"])

    def add_or_update(self):
        name = self.name_var.get().strip()
        phone = self.phone_var.get().strip()
        email = self.email_var.get().strip()
        fav = self.favorite_var.get()

        if not name:
            messagebox.showerror("Error", "Name is required.")
            return

        if name in self.book.name_map:
            self.book.update_contact(name, name, phone, email, fav)
        else:
            try:
                self.book.add_contact(name, phone, email, fav)
            except ValueError as e:
                messagebox.showerror("Error", str(e))
                return

        self.book.save_to_file()
        self.populate()

    def delete_contact(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("Error", "Select a contact first.")
            return
        try:
            self.book.delete_contact(name)
            self.book.save_to_file()
            self.populate()
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def toggle_favorite(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("Error", "Select a contact first.")
            return
        try:
            self.book.toggle_favorite(name)
            self.book.save_to_file()
            self.populate()
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def show_favorites(self):
        contacts = self.book.get_all()
        if self.showing_favorites:
            self.populate()
            self.showing_favorites = False
        else:
            self.filtered_indices = [i for i, c in enumerate(contacts) if c["favorite"]]
            self.populate_listbox_with_indices(self.filtered_indices)
            self.showing_favorites = True

    def sort_by_name(self):
        contacts = self.book.get_all()
        self.filtered_indices.sort(
            key=lambda i: contacts[i]["name"].lower(),
            reverse=not self.sort_ascending,
        )
        self.populate_listbox_with_indices(self.filtered_indices)
        self.sort_ascending = not self.sort_ascending

    def import_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if not path:
            return
        with open(path, "r") as f:
            for line in f:
                parts = line.strip().split(",")
                if len(parts) >= 3:
                    name, phone, email = parts[:3]
                    fav = len(parts) > 3 and parts[3].strip().lower() == "true"
                    try:
                        self.book.add_contact(name, phone, email, fav)
                    except ValueError:
                        pass
        self.book.save_to_file()
        self.populate()

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
        if not path:
            return
        with open(path, "w") as f:
            for c in self.book.get_all():
                f.write(f"{c['name']},{c['phone']},{c['email']},{c['favorite']}\n")
        messagebox.showinfo("Export", f"Contacts exported to {path}")

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()