# 🐾 Pet Vaccination Tracker System

Welcome to an adorable and slightly magical GUI app that helps pet parents stay on top of vaccination and medical history like a pro veterinarian. This is not just a utility — it’s your in-home pet health command center. 🚀

## 🌟 What it does

- Register owner profile (name/address/phone)
- Add pets with details (name/type/breed/age/sex)
- Track vaccine records with date, type, lot number, and vet info
- Store medical records (diagnosis, treatment, veterinarian)
- Edit/delete entries with real-time data integrity across tables
- Automatically keeps pet links synchronized (changing pet name updates all history)
- Friendly navigation with emoji-labeled buttons and smooth pages

## 🎨 Built with

- `Python` (yes, the coding cuddle language)
- `tkinter` for GUI controls, layout, and style
- `sqlite3` for lightweight, file-based data persistence (`petUser.db`)
- `datetime` validation for date fields in records

## 📁 Files included

- `FINAL.py` — complete application logic and GUI
- `assets/` — icons and pictures used by the interface
- `petUser.db` (generated at runtime) — stores owners, pets, shots, and medical events

## 🚀 Run it

From the project folder:

```bash
python FINAL.py
```

If Python says `tkinter` is missing, install or enable it with your platform package manager.

## 🐶 How to use the app

1. Open the app. If no account exists, the Home screen invites you to register.
2. Add your owner profile and submit.
3. Press 🐶 Pets to add each furry friend.
4. Jump to 💉 Vaccine to log boosters and annual vaccines.
5. Save medical notes in 📋 Medical Records to keep the whole life story.
6. Edit or delete entries in-place; the app keeps relationships intact.

## 🛡️ Model behavior (UX features)

- Cool top navigation bar with color-coded buttons
- Live validation: date format must be `YYYY-MM-DD`
- Warning prompts before deletion to prevent accidental tragedy
- Pet deletion cleans up vaccine + medical entries automatically
- Pet names are unique (through database constraint) for identity safety

## 🧩 What makes it creative

- Emoji-themed nav corners:
  - Home `🏠`, Pets `🐶`, Vaccine `💉`, Medical `📋`
- A “pup portrait first” welcome screen vibe
- Cartoon-style color palette for cheerful management
- You can rename pets and the app magically migrates all their history

## 💡 Customize quickly

- Update the icon in `assets/Paw.png` (and maybe the puppy image) for your brand theme
- Adjust the GUI layout sizes in `FINAL.py` if your monitor is a spaceship
- Add new vaccine types in the vaccine form logic if needed

## 🌱 Extensible ideas

- Add reminders/alerts based on next vaccination due date
- Export to CSV / PDF for clinic visits
- Multi-owner support (shared family pets)
- Add photos per pet and per visit for memory lane

---

Have fun! Your pet care data is now organized, adorable, and powerful.

> "A healthy pet has a happy human." 🐾
