"use client";

import { useState } from "react";
import { Contact, Category, Phone, Email } from "@/types/contact";

interface ContactFormProps {
  initialContact?: Contact;
  onSubmit: (contact: Contact) => void;
  onCancel: () => void;
}

const categories: Category[] = ["Family", "Friends", "Work", "Other"];

const PHONE_REGEX = /^[+]?[\d\s()-]{7,20}$/;
const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function makeId() {
  return Math.random().toString(36).slice(2, 10);
}

interface FormErrors {
  fullName?: string;
  phones: Record<string, string>;
  emails: Record<string, string>;
}

export default function ContactForm({ initialContact, onSubmit, onCancel }: ContactFormProps) {
  const [fullName, setFullName] = useState(initialContact?.fullName ?? "");
  const [address, setAddress] = useState(initialContact?.address ?? "");
  const [category, setCategory] = useState<Category>(initialContact?.category ?? "Other");
  const [phones, setPhones] = useState<Phone[]>(
    initialContact?.phones ?? [{ id: makeId(), label: "Mobile", number: "" }]
  );
  const [emails, setEmails] = useState<Email[]>(
    initialContact?.emails ?? [{ id: makeId(), label: "Personal", address: "" }]
  );
  const [errors, setErrors] = useState<FormErrors>({ phones: {}, emails: {} });

  function updatePhone(id: string, number: string) {
    setPhones(phones.map((p) => (p.id === id ? { ...p, number } : p)));
  }

  function updateEmail(id: string, address: string) {
    setEmails(emails.map((e) => (e.id === id ? { ...e, address } : e)));
  }

  function addPhoneField() {
    setPhones([...phones, { id: makeId(), label: "Other", number: "" }]);
  }

  function addEmailField() {
    setEmails([...emails, { id: makeId(), label: "Other", address: "" }]);
  }

  function removePhone(id: string) {
    setPhones(phones.filter((p) => p.id !== id));
  }

  function removeEmail(id: string) {
    setEmails(emails.filter((e) => e.id !== id));
  }

  function validate(): FormErrors {
    const newErrors: FormErrors = { phones: {}, emails: {} };

    if (!fullName.trim()) {
      newErrors.fullName = "Name is required";
    }

    phones.forEach((phone) => {
      if (phone.number.trim() !== "" && !PHONE_REGEX.test(phone.number.trim())) {
        newErrors.phones[phone.id] = "Enter a valid phone number";
      }
    });

    emails.forEach((email) => {
      if (email.address.trim() !== "" && !EMAIL_REGEX.test(email.address.trim())) {
        newErrors.emails[email.id] = "Enter a valid email address";
      }
    });

    return newErrors;
  }

  function hasErrors(e: FormErrors) {
    return Boolean(e.fullName) || Object.keys(e.phones).length > 0 || Object.keys(e.emails).length > 0;
  }

  function handleSubmit(event: React.FormEvent) {
    event.preventDefault();

    const newErrors = validate();
    setErrors(newErrors);

    if (hasErrors(newErrors)) return;

    const contact: Contact = {
      id: initialContact?.id ?? makeId(),
      fullName: fullName.trim(),
      phones: phones.filter((p) => p.number.trim() !== ""),
      emails: emails.filter((e) => e.address.trim() !== ""),
      address: address.trim(),
      category,
      createdAt: initialContact?.createdAt ?? new Date().toISOString(),
    };

    onSubmit(contact);
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4 rounded-lg border bg-white p-4">
      <div>
        <label className="mb-1 block text-sm font-medium">Full name</label>
        <input
          type="text"
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          className={`w-full rounded-md border px-3 py-2 ${errors.fullName ? "border-red-400" : ""}`}
          placeholder="John Doe"
        />
        {errors.fullName && <p className="mt-1 text-sm text-red-500">{errors.fullName}</p>}
      </div>

      <div>
        <label className="mb-1 block text-sm font-medium">Phone numbers</label>
        {phones.map((phone) => (
          <div key={phone.id} className="mb-2">
            <div className="flex gap-2">
              <input
                type="text"
                value={phone.number}
                onChange={(e) => updatePhone(phone.id, e.target.value)}
                className={`flex-1 rounded-md border px-3 py-2 ${errors.phones[phone.id] ? "border-red-400" : ""}`}
                placeholder="+994 50 123 45 67"
              />
              {phones.length > 1 && (
                <button
                  type="button"
                  onClick={() => removePhone(phone.id)}
                  className="px-2 text-slate-400 hover:text-red-500"
                >
                  ✕
                </button>
              )}
            </div>
            {errors.phones[phone.id] && (
              <p className="mt-1 text-sm text-red-500">{errors.phones[phone.id]}</p>
            )}
          </div>
        ))}
        <button type="button" onClick={addPhoneField} className="text-sm text-slate-500 hover:text-slate-800">
          + add another number
        </button>
      </div>

      <div>
        <label className="mb-1 block text-sm font-medium">Emails</label>
        {emails.map((email) => (
          <div key={email.id} className="mb-2">
            <div className="flex gap-2">
              <input
                type="email"
                value={email.address}
                onChange={(e) => updateEmail(email.id, e.target.value)}
                className={`flex-1 rounded-md border px-3 py-2 ${errors.emails[email.id] ? "border-red-400" : ""}`}
                placeholder="john@example.com"
              />
              {emails.length > 1 && (
                <button
                  type="button"
                  onClick={() => removeEmail(email.id)}
                  className="px-2 text-slate-400 hover:text-red-500"
                >
                  ✕
                </button>
              )}
            </div>
            {errors.emails[email.id] && (
              <p className="mt-1 text-sm text-red-500">{errors.emails[email.id]}</p>
            )}
          </div>
        ))}
        <button type="button" onClick={addEmailField} className="text-sm text-slate-500 hover:text-slate-800">
          + add another email
        </button>
      </div>

      <div>
        <label className="mb-1 block text-sm font-medium">Address</label>
        <input
          type="text"
          value={address}
          onChange={(e) => setAddress(e.target.value)}
          className="w-full rounded-md border px-3 py-2"
          placeholder="Baku, Azerbaijan"
        />
      </div>

      <div>
        <label className="mb-1 block text-sm font-medium">Category</label>
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value as Category)}
          className="w-full rounded-md border px-3 py-2"
        >
          {categories.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
      </div>

      <div className="flex gap-2 pt-2">
        <button type="submit" className="rounded-md bg-slate-800 px-4 py-2 text-white hover:bg-slate-700">
          {initialContact ? "Save changes" : "Add contact"}
        </button>
        <button type="button" onClick={onCancel} className="rounded-md border px-4 py-2 hover:bg-slate-50">
          Cancel
        </button>
      </div>
    </form>
  );
}
