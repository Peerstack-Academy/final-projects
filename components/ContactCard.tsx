"use client";

import Link from "next/link";
import { Contact, Category } from "@/types/contact";

interface ContactCardProps {
  contact: Contact;
  onDelete: (id: string) => void;
}

const categoryColors: Record<Category, string> = {
  Family: "bg-rose-50 text-rose-600",
  Friends: "bg-amber-50 text-amber-600",
  Work: "bg-blue-50 text-blue-600",
  Other: "bg-slate-100 text-slate-600",
};

function getInitials(name: string) {
  const parts = name.trim().split(/\s+/);
  const first = parts[0]?.[0] ?? "";
  const last = parts.length > 1 ? parts[parts.length - 1][0] : "";
  return (first + last).toUpperCase();
}

export default function ContactCard({ contact, onDelete }: ContactCardProps) {
  function handleDelete() {
    const confirmed = window.confirm(`Delete ${contact.fullName}?`);
    if (confirmed) onDelete(contact.id);
  }

  return (
    <div className="rounded-lg border bg-white p-4 shadow-sm transition-shadow hover:shadow-md">
      <div className="flex items-start justify-between gap-2">
        <div className="flex items-center gap-3 min-w-0">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-slate-800 text-sm font-medium text-white">
            {getInitials(contact.fullName) || "?"}
          </div>
          <div className="min-w-0">
            <p className="truncate font-medium">{contact.fullName}</p>
            <span className={`inline-block rounded-full px-2 py-0.5 text-xs ${categoryColors[contact.category]}`}>
              {contact.category}
            </span>
          </div>
        </div>
        <div className="flex shrink-0 gap-2 text-sm">
          <Link
            href={`/contact/${contact.id}/edit`}
            className="rounded px-1 text-slate-500 hover:text-slate-800 focus-visible:outline focus-visible:outline-2 focus-visible:outline-slate-400"
          >
            Edit
          </Link>
          <button
            onClick={handleDelete}
            className="rounded px-1 text-slate-500 hover:text-red-500 focus-visible:outline focus-visible:outline-2 focus-visible:outline-red-400"
          >
            Delete
          </button>
        </div>
      </div>

      {contact.phones.length > 0 && (
        <div className="mt-3 space-y-1">
          {contact.phones.map((phone) => (
            <p key={phone.id} className="truncate text-sm text-slate-600">
              {phone.number}
            </p>
          ))}
        </div>
      )}

      {contact.emails.length > 0 && (
        <div className="mt-1 space-y-1">
          {contact.emails.map((email) => (
            <p key={email.id} className="truncate text-sm text-slate-600">
              {email.address}
            </p>
          ))}
        </div>
      )}

      {contact.address && <p className="mt-2 truncate text-sm text-slate-500">{contact.address}</p>}
    </div>
  );
}
