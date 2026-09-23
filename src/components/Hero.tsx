export default function Hero() {
  return (
    <section id="top" className="border-b border-line px-6 pt-14 pb-16 lg:px-8 lg:pt-20 lg:pb-24">
      <div className="mx-auto max-w-5xl">
        <p className="eyebrow">Atel Digital</p>
        
        <h1 className="mt-5 max-w-3xl text-4xl font-black leading-[1.1] sm:text-5xl lg:text-[56px]">
          Sosial medianızı biz idarə edək. 
        </h1>

        <p className="mt-6 max-w-xl text-[17px] leading-relaxed text-mute">
          Hansı xidmətə ehtiyacınız var, onu seçirsiniz. Aylıq sayını yazırsınız və qiymət
          elə həmin anda hesablanır.
        </p>

        <div className="mt-8 flex flex-wrap gap-3">
          <a href="#services" className="btn">Xidmətləri seç</a>
          <a href="#how-it-works" className="btn-2">Necə işləyir?</a>
        </div>

        <p className="mt-10 max-w-lg border-t border-line pt-5 text-sm text-faint">
          Qiymətlər 2 AZN-dən başlayır. Sifariş üçün qeydiyyatdan keçmək lazım deyil,
          hər şey WhatsApp üzərindən gedir.
        </p>
      </div>
    </section>
  )
}
