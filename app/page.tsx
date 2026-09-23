"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Contact, Category } from "@/types/contact";
import { getContacts, deleteContact } from "@/lib/localStorage";
import Navbar from "@/components/Navbar";
import ContactList from "@/components/ContactList";
import SearchBar from "@/components/SearchBar";
import FilterPanel from "@/components/FilterPanel";

export default function Home() {
  const [contacts, setContacts] = useState<Contact[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState<Category | "All">("All");

  useEffect(() => {
    setContacts(getContacts());
    setIsLoading(false);
  }, []);

  function handleDelete(id: string) {
    const updated = deleteContact(id);
    setContacts(updated);
  }

  const filteredContacts = contacts.filter((contact) => {
    const matchesCategory = category === "All" || contact.category === category;
    const matchesSearch = contact.fullName.toLowerCase().includes(search.toLowerCase());
    return matchesCategory && matchesSearch;
  });

  return (
    <>
      <Navbar />
      <main className="mx-auto max-w-5xl p-4 sm:p-6">
        <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <h1 className="text-2xl font-semibold">Contacts</h1>
          <Link
            href="/contacts/new"
            className="inline-block rounded-md bg-slate-800 px-4 py-2 text-center text-white hover:bg-slate-700 focus-visible:outline focus-visible:outline-2 focus-visible:outline-slate-500"
          >
            + Add contact
          </Link>
        </div>

        {isLoading ? (
          <p className="text-slate-400">Loading contacts...</p>
        ) : (
          <>
            <div className="mb-4 space-y-3">
              <SearchBar value={search} onChange={setSearch} />
              <FilterPanel selected={category} onChange={setCategory} />
            </div>

            <ContactList
              contacts={filteredContacts}
              onDelete={handleDelete}
              hasAnyContacts={contacts.length > 0}
            />
          </>
        )}
      </main>
    </>
  );
}
