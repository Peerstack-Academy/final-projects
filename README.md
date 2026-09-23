# Address Book

Simple address book app built for my front-end graduation project. Lets you add, search, filter, edit and delete contacts, all saved in the browser's LocalStorage (no backend).

## Tech stack

- Next.js 14 (App Router)
- TypeScript
- Tailwind CSS

## Running it locally

```
npm install
npm run dev
```

Then open http://localhost:3000

## Project structure

```
app/
  layout.tsx                     root layout
  page.tsx                       home page: contact list, search, filter
  globals.css
  contacts/new/page.tsx          add contact page
  contact/[id]/edit/page.tsx     edit contact page (dynamic route by id)
components/
  Navbar.tsx
  ContactList.tsx
  ContactCard.tsx
  ContactForm.tsx     shared add/edit form with validation, used by both routes
  SearchBar.tsx
  FilterPanel.tsx
types/
  contact.ts          Contact, Phone, Email, Category types
lib/
  localStorage.ts      get/add/update/delete contacts in LocalStorage
```

## Routes

- `/` — contact list, search, category filter
- `/contacts/new` — add a new contact
- `/contact/[id]/edit` — edit an existing contact

## Features

- Add, edit, delete contacts
- A contact can have more than one phone number and email
- Search by name
- Filter by category (Family / Friends / Work / Other)
- Form validation (name required, phone and email checked for valid format)
- Empty states for "no contacts yet" and "no results for this search"
- Responsive layout, works on mobile

## Notes

- Data is stored only in the browser's LocalStorage, so it's per-device/per-browser and clears if site data is cleared.
- IDs are generated client-side with a small random string helper (`makeId` in ContactForm), not a proper UUID library, since this didn't need to be that robust for this project.

## Possible future improvements

- Avatar image upload (currently just initials)
- Grouping contacts into custom groups (type already supports `groupIds`, not wired up yet)
- Export/import contacts as JSON
