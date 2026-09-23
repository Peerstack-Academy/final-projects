"use client";

import { useRouter } from "next/navigation";
import { Contact } from "@/types/contact";
import { addContact } from "@/lib/localStorage";
import Navbar from "@/components/Navbar";
import ContactForm from "@/components/ContactForm";

export default function NewContactPage() {
  const router = useRouter();

  function handleSubmit(contact: Contact) {
    addContact(contact);
    router.push("/");
  }

  function handleCancel() {
    router.push("/");
  }

  return (
    <>
      <Navbar />
      <main className="mx-auto max-w-2xl p-4 sm:p-6">
        <h1 className="mb-6 text-2xl font-semibold">Add contact</h1>
        <ContactForm onSubmit={handleSubmit} onCancel={handleCancel} />
      </main>
    </>
  );
}
