# Contact Book Manager (Python CLI)

A command-line contact book that saves your contacts to a JSON file, so they're still there the next time you run it. Built with only Python's standard library — no extra packages to install.

## How to run
```bash
python contact_book.py
```
Requires Python 3.7+. No external dependencies.

## Features
- **Add, search, update, delete** contacts through a numbered menu
- **Input validation** for phone numbers and email addresses (using regex)
- **Persistent storage** — contacts are saved to `contacts.json` automatically after every change
- **CSV export** — generate a `contacts_export.csv` you could open in Excel/Sheets
- **Partial, case-insensitive search** by name

## What this demonstrates (for your resume / interview talking points)
- Object-oriented design: a `Contact` class for one entry, a `ContactBook` class that owns the collection and the file I/O
- File handling with both `json` and `csv` modules
- Regex-based input validation
- Defensive programming — handling a missing or corrupted data file without crashing
- A clean separation between "data/logic" (the classes) and "interface" (the menu loop in `main()`)

## File structure
```
01-contact-book/
└── contact_book.py   # everything lives in one file, organized into sections:
                       #   Contact class -> ContactBook class -> validation
                       #   helpers -> CLI helpers -> main() menu loop
```
Running it will create `contacts.json` next to the script — that's your saved data.

## Ideas to extend it further
- Add a `tkinter` GUI on top of the same `ContactBook` class
- Group contacts and let users filter/list by category
- Add "favorite" contacts or a quick-dial shortlist
- Swap the JSON file for a real database (SQLite) once you're comfortable with the `sqlite3` module
