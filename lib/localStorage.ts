import { Contact } from "@/types/contact";

export const STORAGE_KEY = "address-book-contacts";

export function getContacts(): Contact[] {
  if (typeof window === "undefined") return [];

  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) return [];

  try {
    return JSON.parse(raw) as Contact[];
  } catch {
    return [];
  }
}

export function saveContacts(contacts: Contact[]) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(contacts));
}

export function addContact(contact: Contact): Contact[] {
  const contacts = getContacts();
  const updated = [...contacts, contact];
  saveContacts(updated);
  return updated;
}

export function updateContact(id: string, data: Partial<Contact>): Contact[] {
  const contacts = getContacts();
  const updated = contacts.map((c) => (c.id === id ? { ...c, ...data } : c));
  saveContacts(updated);
  return updated;
}

export function deleteContact(id: string): Contact[] {
  const contacts = getContacts();
  const updated = contacts.filter((c) => c.id !== id);
  saveContacts(updated);
  return updated;
}
