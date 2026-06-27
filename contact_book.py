"""
Contact Book Manager
=====================
A command-line contact book that demonstrates Python fundamentals:
classes, file I/O (JSON + CSV), exception handling, list/dict
operations, and a simple menu-driven CLI loop.

Run it with:
    python contact_book.py

Data is saved to contacts.json in the same folder, so your contacts
persist between runs.
"""

import json
import csv
import os
import re

DATA_FILE = "contacts.json"


class Contact:
    """A single contact entry."""

    def __init__(self, name, phone, email="", category="General"):
        self.name = name
        self.phone = phone
        self.email = email
        self.category = category

    def to_dict(self):
        """Convert this Contact into a plain dict, for JSON storage."""
        return {
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
            "category": self.category,
        }

    @classmethod
    def from_dict(cls, data):
        """Build a Contact back from a dict loaded from JSON."""
        return cls(data["name"], data["phone"], data.get("email", ""), data.get("category", "General"))

    def __str__(self):
        email_part = f" | {self.email}" if self.email else ""
        return f"{self.name:<20} {self.phone:<15} {self.category:<10}{email_part}"


class ContactBook:
    """Holds a collection of Contact objects and handles persistence."""

    def __init__(self, filename=DATA_FILE):
        self.filename = filename
        self.contacts = []
        self.load()

    # ---------- persistence ----------
    def load(self):
        """Load contacts from the JSON file, if it exists."""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    raw = json.load(f)
                self.contacts = [Contact.from_dict(item) for item in raw]
            except (json.JSONDecodeError, KeyError):
                print("⚠️  Could not read existing data file, starting fresh.")
                self.contacts = []
        else:
            self.contacts = []

    def save(self):
        """Write all contacts back out to the JSON file."""
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump([c.to_dict() for c in self.contacts], f, indent=2)

    # ---------- core operations ----------
    def add(self, contact):
        self.contacts.append(contact)
        self.save()

    def find_by_name(self, keyword):
        """Case-insensitive partial match on the name."""
        keyword = keyword.lower()
        return [c for c in self.contacts if keyword in c.name.lower()]

    def delete(self, keyword):
        matches = self.find_by_name(keyword)
        if not matches:
            return 0
        self.contacts = [c for c in self.contacts if c not in matches]
        self.save()
        return len(matches)

    def update(self, search_name, **fields):
        """Update the first contact matching `search_name` with given fields."""
        matches = self.find_by_name(search_name)
        if not matches:
            return False
        target = matches[0]
        for key, value in fields.items():
            if value:  # only overwrite if a new value was actually given
                setattr(target, key, value)
        self.save()
        return True

    def all_sorted(self):
        return sorted(self.contacts, key=lambda c: c.name.lower())

    def export_csv(self, path="contacts_export.csv"):
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "Phone", "Email", "Category"])
            for c in self.all_sorted():
                writer.writerow([c.name, c.phone, c.email, c.category])
        return path


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def is_valid_phone(phone):
    """Accepts digits, spaces, dashes, parentheses, and an optional leading +."""
    return bool(re.fullmatch(r"\+?[\d\s\-()]{7,15}", phone))


def is_valid_email(email):
    if email == "":
        return True  # email is optional
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}", email))


# ---------------------------------------------------------------------------
# CLI helpers
# ---------------------------------------------------------------------------

def prompt_contact_fields(existing=None):
    """Ask the user for contact fields. If `existing` is given, blank input
    keeps the existing value (used for editing)."""
    label_suffix = " (leave blank to keep current)" if existing else ""

    while True:
        name = input(f"Name{label_suffix}: ").strip()
        if name or existing:
            break
        print("  Name is required.")
    name = name or (existing.name if existing else "")

    while True:
        phone = input(f"Phone{label_suffix}: ").strip()
        if not phone and existing:
            phone = existing.phone
            break
        if is_valid_phone(phone):
            break
        print("  That doesn't look like a valid phone number. Try again (e.g. 555-123-4567).")

    while True:
        email = input(f"Email (optional){label_suffix}: ").strip()
        if not email and existing:
            email = existing.email
            break
        if is_valid_email(email):
            break
        print("  That doesn't look like a valid email. Try again, or leave blank.")

    category = input(f"Category (e.g. Work / Family / Friend){label_suffix}: ").strip()
    if not category:
        category = existing.category if existing else "General"

    return name, phone, email, category


def print_header(title):
    print("\n" + "=" * 50)
    print(title.center(50))
    print("=" * 50)


def print_contacts(contacts):
    if not contacts:
        print("No contacts to show.")
        return
    print(f"{'NAME':<20} {'PHONE':<15} {'CATEGORY':<10} EMAIL")
    print("-" * 60)
    for c in contacts:
        print(c)


# ---------------------------------------------------------------------------
# Main menu loop
# ---------------------------------------------------------------------------

MENU = """
1. Add a contact
2. View all contacts
3. Search contacts
4. Update a contact
5. Delete a contact
6. Export to CSV
7. Quit
"""


def main():
    book = ContactBook()
    print_header("CONTACT BOOK")
    print(f"Loaded {len(book.contacts)} existing contact(s) from {DATA_FILE}.")

    while True:
        print(MENU)
        choice = input("Choose an option (1-7): ").strip()

        if choice == "1":
            print_header("ADD CONTACT")
            name, phone, email, category = prompt_contact_fields()
            book.add(Contact(name, phone, email, category))
            print(f"✅ Added {name}.")

        elif choice == "2":
            print_header("ALL CONTACTS")
            print_contacts(book.all_sorted())

        elif choice == "3":
            keyword = input("Search by name: ").strip()
            results = book.find_by_name(keyword)
            print_header(f"RESULTS FOR '{keyword}'")
            print_contacts(results)

        elif choice == "4":
            keyword = input("Name of the contact to update: ").strip()
            matches = book.find_by_name(keyword)
            if not matches:
                print("No matching contact found.")
                continue
            existing = matches[0]
            print(f"Editing: {existing}")
            name, phone, email, category = prompt_contact_fields(existing=existing)
            book.update(keyword, name=name, phone=phone, email=email, category=category)
            print("✅ Contact updated.")

        elif choice == "5":
            keyword = input("Name of the contact to delete: ").strip()
            confirm = input(f"Are you sure you want to delete contacts matching '{keyword}'? (y/n): ")
            if confirm.lower() == "y":
                count = book.delete(keyword)
                print(f"🗑️  Deleted {count} contact(s)." if count else "No matching contact found.")

        elif choice == "6":
            path = book.export_csv()
            print(f"📄 Exported {len(book.contacts)} contact(s) to {path}.")

        elif choice == "7":
            print("Goodbye! 👋")
            break

        else:
            print("Please choose a number from 1 to 7.")


if __name__ == "__main__":
    main()
