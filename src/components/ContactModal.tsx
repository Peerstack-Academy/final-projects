import { useEffect, useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { contactSchema, type ContactForm } from '../utils/validation'
import { buildWhatsappUrl } from '../utils/whatsapp'
import type { SelectedService } from '../data/servicesData'

type Props = {
  open: boolean
  onClose: () => void
  selectedServices: SelectedService[]
  total: number
}

export default function ContactModal({ open, onClose, selectedServices, total }: Props) {
  const [submitting, setSubmitting] = useState(false)
  const { register, handleSubmit, reset, formState: { errors } } = useForm<ContactForm>({ resolver: zodResolver(contactSchema) })

  // modal baglananda formu temizleyirem, yoxsa kohne yazi qalir
  useEffect(() => {
    if (!open) reset()
  }, [open, reset])
  
  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (e.key === 'Escape') {
        onClose()
      }
    }
    if (open) document.addEventListener('keydown', onKey) 
    return () => document.removeEventListener('keydown', onKey)
  }, [open, onClose])

  if (!open) return null

  function onSubmit(data: ContactForm) {
    setSubmitting(true)
    const url = buildWhatsappUrl({ ...data, selectedServices, total })
    
    // window.open-i setTimeout icinde cagirmisdim, pop-up blocker kesirdi.
    // burda, birbasa submit-in icinde isleyir.
    window.open(url, '_blank', 'noopener,noreferrer')
    
    setSubmitting(false)
    onClose()
  }
  
  return (
    <div className="fixed inset-0 z-50 flex items-end justify-center bg-ink/60 sm:items-center sm:px-6">
      <div role="dialog" className="max-h-[92vh] w-full overflow-y-auto border border-ink bg-paper p-6 sm:max-w-md sm:p-8">
        <div className="flex items-start justify-between gap-4">
          <h3 className="text-xl font-black">Biznesiniz haqqında yazın</h3>
          <button onClick={onClose} aria-label="Bağla" className="h-8 w-8 shrink-0 border border-ink text-lg leading-none hover:bg-ink hover:text-paper">×</button>
        </div>
        
        <p className="mt-3 text-sm text-mute">
          Bu məlumatlar seçdiyiniz xidmətlərlə birlikdə WhatsApp mesajına yazılacaq.
        </p>

        <form onSubmit={handleSubmit(onSubmit)} className="mt-6">
          <label className="mb-4 block">
            <span className="mb-1.5 block text-xs font-bold">Biznes adı</span>
            <input {...register('business')} type="text" placeholder="Məs. ABC Restaurant" className="inp" />
            {errors.business && <span className="mt-1 block text-xs font-semibold text-error">{errors.business.message}</span>}
          </label>

          <label className="mb-4 block"> 
            <span className="mb-1.5 block text-xs font-bold">Instagram hesabı</span>
            <input {...register('instagram')} type="text" placeholder="@abcrestaurant" className="inp" />
            {errors.instagram && <span className="mt-1 block text-xs font-semibold text-error">{errors.instagram.message}</span>}
          </label>

          <label className="mb-4 block">
            <span className="mb-1.5 block text-xs font-bold">Qeyd (istəyə bağlı)</span>
            <textarea {...register('note')} rows={4} placeholder="Nə tip kontent istədiyinizi qısa yazın." className="inp resize-none" /> 
            {errors.note && <span className="mt-1 block text-xs font-semibold text-error">{errors.note.message}</span>}
          </label>
          
          <div className="mt-2 flex items-center justify-between border-y border-ink py-3">
            <span className="text-sm font-bold">Yekun</span>
            <span className="text-lg font-black text-brand-ink">{total} AZN</span>
          </div>
          
          <button type="submit" disabled={submitting} className="btn mt-5 w-full">
            {submitting ? 'Göndərilir...' : 'WhatsApp ilə göndər'}
          </button>
        </form>
      </div>
    </div>
  )
}
