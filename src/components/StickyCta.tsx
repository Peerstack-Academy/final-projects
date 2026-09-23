type Props = {
  total: number
  itemCount: number
  onOpenContact: () => void
}

export default function StickyCta({ total, itemCount, onOpenContact }: Props) {
  if (itemCount === 0) return null

  return (
    <div className="fixed inset-x-0 bottom-0 z-30 border-t border-ink bg-mist px-6 py-3 lg:px-8">
      <div className="mx-auto flex max-w-5xl items-center justify-between gap-4">
        <div>
          <p className="text-[11px] text-faint">{itemCount} xidmət seçilib</p>
          <p className="text-lg font-black text-brand-ink">{total} AZN</p>
        </div>
        <button onClick={onOpenContact} className="btn" style={{ padding: '9px 18px' }}>Sifariş et</button>
      </div>
    </div>
  )
}
