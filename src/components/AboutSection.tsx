export default function AboutSection() {
  return (
    <section id="about" className="border-b border-line bg-mist px-6 py-16 lg:px-8 lg:py-28"> 
      <div className="mx-auto grid max-w-5xl gap-10 lg:grid-cols-2 lg:gap-16">
        <div>
          <p className="eyebrow">Haqqımızda</p>
          <h2 className="mt-4 text-3xl font-black leading-tight sm:text-4xl">
            Kiçik komandayıq, işi özümüz görürük
          </h2>
          
          <p className="mt-5 text-mute leading-relaxed">
            Atel Digital Bakıda fəaliyyət göstərir. Əsasən restoranlar, mağazalar və şəxsi
            brendlərlə işləyirik. Hazır paketlər satmırıq, çünki hər biznesin ehtiyacı
            fərqli olur. Kiməsə ayda 20 post lazımdır, kiminsə isə yalnız reels montajına
            ehtiyacı var.
          </p>

          <p className="mt-4 text-mute leading-relaxed">
            Bu səhifəni ona görə düzəltdik ki, qiyməti soruşmaq üçün əvvəlcədən yazışmağa 
            ehtiyac qalmasın.
          </p>
        </div>

        <div className="lg:pt-14">
          <ul className="text-sm">
            <li className="border-t border-line py-4">
              <p className="font-bold">Hər iş üçün ayrıca razılaşma</p> 
              <p className="mt-1 text-mute">Uzunmüddətli müqavilə imzalamağa məcbur deyilsiniz.</p>
            </li>

            <li className="border-t border-line py-4">
              <p className="font-bold">Dizaynlar brendinizin üslubunda</p>
              <p className="mt-1 text-mute">
                Rəng, şrift və ton sizin loqonuza uyğunlaşdırılır. Loqonuz yoxdursa onu da
                hazırlaya bilərik. 
              </p>
            </li>
            
            <li className="border-y border-line py-4">
              <p className="font-bold">Düzəlişlər qiymətə daxildir</p>
              <p className="mt-1 text-mute">Hər material üzrə iki dəfə düzəliş edirik.</p>
            </li>
          </ul>
        </div>
      </div>
    </section>
  )
}
