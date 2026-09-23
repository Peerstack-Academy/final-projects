import Logo from "./Logo";

export default function Footer() {
  const year = new Date().getFullYear();

  return (
    <footer id="contact" className="px-6 py-14 lg:px-8">
      <div className="mx-auto max-w-5xl">
        <div className="flex flex-col gap-10 sm:flex-row sm:justify-between">
          <div className="max-w-xs">
            <Logo className="text-lg" /> 
            <p className="mt-3 text-sm text-mute">
              Restoranlar, mağazalar və şəxsi brendlər üçün SMM xidmətləri. Bakı, Azərbaycan.
            </p>
          </div>

          <div className="flex gap-12 sm:gap-16">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.14em] text-faint">Səhifə</p>
              <div className="mt-4 flex flex-col gap-2 text-sm">
                <a href="#services" className="hover:text-brand-ink">Xidmətlər</a>
                <a href="#how-it-works" className="hover:text-brand-ink">Necə işləyir</a>
                <a href="#about" className="hover:text-brand-ink">Haqqımızda</a>
              </div>
            </div>
            
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.14em] text-faint">Əlaqə</p>
              <div className="mt-4 flex flex-col gap-2 text-sm">
                <a href="mailto:info@ateldigital.az" className="hover:text-brand-ink">info@ateldigital.az</a>
                <a href="https://www.instagram.com/ateldigital/" target="_blank" rel="noreferrer" className="hover:text-brand-ink">Instagram</a>
                <a href="https://wa.me/994557090107" target="_blank" rel="noreferrer" className="hover:text-brand-ink">WhatsApp</a>
              </div>
            </div>
          </div>
        </div>

        <div className="mt-12 flex flex-col gap-3 border-t border-line pt-6 text-xs text-faint sm:flex-row sm:justify-between">
          <p>{year} Atel Digital. Bütün hüquqlar qorunur.</p>
          <div className="flex gap-5"> 
            <a href="qaydalar.html" className="underline hover:text-brand-ink">İstifadə şərtləri</a>
            <a href="mexfilik.html" className="underline hover:text-brand-ink">Məxfilik siyasəti</a>
          </div>
        </div>
      </div>
    </footer>
  );
}
