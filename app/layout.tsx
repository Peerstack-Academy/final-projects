import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Address Book",
  description: "Simple address book app built with Next.js and LocalStorage",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
