import { describe, it, expect } from 'vitest'
import { buildWhatsappUrl } from './whatsapp'
import type { SelectedService } from '../data/servicesData'

// linkin text hissesini oxunakli hala getirir
function textOf(url: string) {
  return decodeURIComponent(url.split('?text=')[1])
}

const secilenler: SelectedService[] = [
  { id: 'post-design', name: 'Post Dizaynı', unit: 'ədəd', unitPrice: 5, tag: 'Vizual kontent', description: '', quantity: 2 },
  { id: 'reels-editing', name: 'Reels Montajı', unit: 'ədəd', unitPrice: 10, tag: 'Video', description: '', quantity: 1 },
]

describe('buildWhatsappUrl', () => {
  it('wa.me linki qaytarir', () => {
    const url = buildWhatsappUrl({ selectedServices: secilenler, total: 20 })
    expect(url.startsWith('https://wa.me/')).toBe(true)
  })

  it('her xidmeti sayi ve mebleqi ile yazir', () => {
    const t = textOf(buildWhatsappUrl({ selectedServices: secilenler, total: 20 }))
    expect(t).toContain('- Post Dizaynı: 2 ədəd (10 AZN)')
    expect(t).toContain('- Reels Montajı: 1 ədəd (10 AZN)')
  })

  it('yekun mebleqi yazir', () => {
    const t = textOf(buildWhatsappUrl({ selectedServices: secilenler, total: 20 }))
    expect(t).toContain('Yekun: 20 AZN')
  })
  
  it('biznes ve instagram verilibse elave edir', () => {
    const t = textOf(buildWhatsappUrl({ business: 'ABC Kafe', instagram: '@abckafe', selectedServices: secilenler, total: 20 }))
    expect(t).toContain('Biznes: ABC Kafe')
    expect(t).toContain('Instagram: @abckafe')
  })

  it('bos qeyd ucun Qeyd bolmesini yazmir', () => {
    const t = textOf(buildWhatsappUrl({ note: '', selectedServices: secilenler, total: 20 }))
    expect(t).not.toContain('Qeyd:')
  })

  it('qeyd verilibse yazir', () => {
    const t = textOf(buildWhatsappUrl({ note: 'menyu sekilleri lazimdir', selectedServices: secilenler, total: 20 }))
    expect(t).toContain('Qeyd:')
    expect(t).toContain('menyu sekilleri lazimdir')
  })
})
