import type { SelectedService } from "../data/servicesData";

type Props = {
  selectedServices: SelectedService[];
  total: number;
  onOpenContact: () => void;
};

export default function OrderSummary({ selectedServices, total, onOpenContact }: Props) {
  const isEmpty = selectedServices.length === 0;
  
  return (
    <section id="order-summary" className="border-b border-line px-6 py-14 lg:px-8 lg:py-20">
      <div className="box mx-auto max-w-2xl p-6 sm:p-9">
        <h2 className="text-2xl font-black">Sifarişiniz</h2>
        
        {isEmpty && (
          <p className="mt-5 text-sm text-mute">
            Hələ heç nə seçilməyib. Yuxarıdakı siyahıdan başlaya bilərsiniz.
          </p> 
        )}

        {!isEmpty && (
          <table className="mt-6 w-full text-sm">
            <tbody>
              {selectedServices.map((s) => (
                <tr key={s.id} className="border-b border-line">
                  <td className="py-3 pr-3">
                    <span className="font-semibold">{s.name}</span>
                    <span className="block text-xs text-faint">{s.quantity} {s.unit} x {s.unitPrice} AZN</span>
                  </td>
                  <td className="py-3 text-right font-bold whitespace-nowrap">{s.quantity * s.unitPrice} AZN</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}

        <div className="mt-7 flex flex-col gap-5 border-t border-ink pt-5 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-xs font-bold uppercase tracking-[0.14em] text-faint">Yekun məbləğ</p>
            <p className="mt-1 text-3xl font-black text-brand">{total} AZN</p>
          </div>
          
          <button onClick={onOpenContact} disabled={isEmpty} className="btn w-full sm:w-auto">Sifarişi göndər</button>
        </div>
        
        <p className="mt-4 text-xs text-faint">
          Göndər düyməsi sizi WhatsApp-a yönləndirir. Ödəniş burda alınmır.
        </p>
      </div>
    </section>
  );
}
