"use client";

import { useEffect, useState } from "react";
import { useRouter, useParams } from "next/navigation";
import { Contact } from "@/types/contact";
import { getContacts, updateContact } from "@/lib/localStorage";
import Navbar from "@/components/Navbar";
import ContactForm from "@/components/ContactForm";

export default function EditContactPage() {
  const router = useRouter();
  const params = useParams();
  const id = params.id as string;

  const [contact, setContact] = useState<Contact | undefined>(undefined);
  const [notFound, setNotFound] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const contacts = getContacts();
    const found = contacts.find((c) => c.id === id);
    if (found) {
      setContact(found);
    } else {
      setNotFound(true);
    }
    setIsLoading(false);
  }, [id]);

  function handleSubmit(updated: Contact) {
    updateContact(id, updated);
    router.push("/");
  }

  function handleCancel() {
    router.push("/");
  }

  return (
    <>
      <Navbar />
      <main className="mx-auto max-w-2xl p-4 sm:p-6">
        <h1 className="mb-6 text-2xl font-semibold">Edit contact</h1>

        {isLoading && <p className="text-slate-400">Loading...</p>}

        {!isLoading && notFound && (
          <p className="text-slate-500">
            This contact doesn&apos;t exist anymore.{" "}
            <button onClick={() => router.push("/")} className="underline">
              Go back
            </button>
          </p>
        )}

        {!isLoading && contact && (
          <ContactForm initialContact={contact} onSubmit={handleSubmit} onCancel={handleCancel} />
        )}
      </main>
    </>
  );
}
