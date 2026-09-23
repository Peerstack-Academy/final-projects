"use client";

import { Contact } from "@/types/contact";
import ContactCard from "./ContactCard";

interface ContactListProps {
  contacts: Contact[];
  onDelete: (id: string) => void;
  hasAnyContacts: boolean;
}

export default function ContactList({ contacts, onDelete, hasAnyContacts }: ContactListProps) {
  if (contacts.length === 0) {
    return (
      <div className="rounded-lg border border-dashed py-12 text-center">
        <p className="text-slate-600">
          {hasAnyContacts ? "No contacts match your search." : "No contacts yet."}
        </p>
        {!hasAnyContacts && (
          <p className="mt-1 text-sm text-slate-400">Add your first contact using the button above.</p>
        )}
      </div>
    );
  }

  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {contacts.map((contact) => (
        <ContactCard key={contact.id} contact={contact} onDelete={onDelete} />
      ))}
    </div>
  );
}
