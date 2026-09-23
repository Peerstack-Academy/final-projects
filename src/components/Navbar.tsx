import { useState } from "react";
import Logo from "./Logo";

const links = [
  { href: "#services", label: "Xidmətlər" },
  { href: "#how-it-works", label: "Necə işləyir" },
  { href: "#about", label: "Haqqımızda" },
];

export default function Navbar() {
  const [open, setOpen] = useState(false);

  function toggle() {
    setOpen(!open);
  }

  return (
    <header className="sticky top-0 z-40 border-b border-ink bg-paper">
      <nav className="mx-auto flex max-w-5xl items-center justify-between px-6 py-4 lg:px-8">
        <a href="#top"><Logo className="text-xl" /></a>

        <div className="hidden items-center gap-7 md:flex">
          {links.map((l) => (
            <a key={l.href} href={l.href} className="text-sm font-semibold hover:text-brand-ink">{l.label}</a>
          ))}
          <a href="#services" className="btn" style={{ padding: "8px 16px" }}>Sifariş ver</a>
        </div>

        {/* mobil menyu */}
        <button onClick={toggle} aria-label="Menyu" className="flex h-9 w-9 flex-col items-center justify-center gap-[5px] border border-ink md:hidden">
            <span className="h-[2px] w-4 bg-ink" />
            <span className="h-[2px] w-4 bg-ink" />
            <span className="h-[2px] w-4 bg-ink" />
        </button>
      </nav>
      
      {open ? (
        <div className="border-t border-line px-6 py-4 md:hidden">
          <div className="flex flex-col gap-3">
            {links.map((l) => (
              <a
                key={l.href}
                href={l.href}
                onClick={() => setOpen(false)}
                className="text-sm font-semibold"
              >
                {l.label}
              </a>
            ))}
            <a href="#services" onClick={() => setOpen(false)} className="btn mt-2 text-center">Sifariş ver</a>
          </div>
        </div>
      ) : null}
    </header>
  );
}
