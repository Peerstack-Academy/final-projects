import type { Service } from '../data/servicesData'

type Props = {
  service: Service
  quantity: number
  onIncrement: (id: string) => void
  onDecrement: (id: string) => void
  onActivate: (id: string) => void
}

export default function ServiceCard({ service, quantity, onIncrement, onDecrement, onActivate }: Props) {
  const active = quantity > 0

  let cls = 'flex flex-col gap-4 border-b border-line py-5 sm:flex-row sm:items-center sm:justify-between'
  if (active) {
    cls = cls + ' bg-brand-soft px-4'
  }

  return (
    <div className={cls}>
      <div className="max-w-md"> 
        <p className="font-bold">{service.name}</p>
        <p className="mt-1 text-sm leading-relaxed text-mute">{service.description}</p>
      </div>

      <div className="flex shrink-0 flex-wrap items-center gap-x-5 gap-y-3">
        <span className="text-sm whitespace-nowrap text-faint">{service.unitPrice} AZN / {service.unit}</span>

        {!active ? (
          <button onClick={() => onActivate(service.id)} className="btn-2" style={{ padding: '7px 18px' }}>Seç</button>
        ) : (
          <div className="flex items-center gap-3">
            <button onClick={() => onDecrement(service.id)} aria-label="azalt" className="h-8 w-8 border border-ink font-bold hover:bg-ink hover:text-paper">-</button>
            <span className="w-8 text-center font-bold">{quantity}</span>
            <button onClick={() => onIncrement(service.id)} aria-label="artir" className="h-8 w-8 border border-ink font-bold hover:bg-ink hover:text-paper">+</button>
            
            <span className="w-20 text-right text-sm font-bold">{quantity * service.unitPrice} AZN</span>
          </div>
        )}
      </div>
    </div>
  )
}
