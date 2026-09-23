const steps = [
  { title: 'Xidmətləri seçin', desc: 'Siyahıdan sizə lazım olanları işarələyin.' },
  { title: 'Sayını təyin edin', desc: 'Ayda neçə ədəd lazımdırsa, o qədər yazın. Qiymət özü yenilənir.' },
  { title: 'Formu doldurun', desc: 'Biznesin adı və Instagram hesabı kifayətdir, qeyd yazmaq isteye baglidir.' },
  { title: 'Qalanını WhatsApp-da danışırıq', desc: 'Sifariş bizə mesaj kimi gəlir.' },
]

export default function HowItWorks() {
  return (
    <section id="how-it-works" className="border-b border-line px-6 py-16 lg:px-8 lg:py-24">
      <div className="mx-auto max-w-3xl">
        <h2 className="text-3xl font-black sm:text-4xl">Necə işləyir?</h2>
        
        <ol className="mt-9">
          {steps.map((s, i) => (
            <li key={s.title} className="flex gap-5 border-t border-line py-5">
              <span className="w-6 shrink-0 text-lg font-black text-brand-ink">{i + 1}</span> 
              <div>
                <p className="font-bold">{s.title}</p>
                <p className="mt-1 text-sm text-mute">{s.desc}</p>
              </div>
            </li>
          ))}
        </ol>
      </div> 
    </section>
  )
}
