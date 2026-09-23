// butun qiymetler AZN-dir.
// yeni xidmet elave edende tag-i mutleq yaz, yoxsa ayrica qrup kimi cixir.
export type Service = {
  id: string
  name: string
  unit: string
  unitPrice: number
  tag: string
  description: string
}

// secilenlerde ustelik say da olur
export type SelectedService = Service & { quantity: number }

export const services: Service[] = [
  {
    id: 'post-design',
    name: 'Post Dizaynı',
    unit: 'ədəd',
    unitPrice: 5,
    tag: 'Vizual kontent',
    description: 'Instagram və Facebook üçün brendinizin üslubunda statik post dizaynı.',
  },
  {
    id: 'story-design',
    name: 'Story Dizaynı',
    unit: 'ədəd',
    unitPrice: 3,
    tag: 'Vizual kontent',
    description: 'Gündəlik paylaşım üçün story şablonları',
  },
  {
    id: 'copywriting', 
    name: 'Kopirayting',
    unit: 'ədəd',
    unitPrice: 2,
    tag: 'Mətn',
    description: 'Postlar üçün mətn yazılması, hashtag seçimi daxil.',
  },
  
  {
    id: 'motion-video',
    name: 'Motion Video',
    unit: 'ədəd',
    unitPrice: 15,
    tag: 'Video',
    description: 'Reklam və təqdimatlar üçün 15-30 saniyəlik hərəkətli video. Səsləndirmə lazımdırsa ayrıca danışırıq.',
  },
  {
    id: 'reels-editing',
    name: 'Reels Montajı',
    unit: 'ədəd',
    unitPrice: 10,
    tag: 'Video',
    description: 'Xam çəkilişlərin Reels formatında montajı, altyazı və musiqi ilə.',
  },
  {
    id: 'photo-shoot', name: 'Foto Çəkiliş', unit: 'sessiya', unitPrice: 60,
    tag: 'Çəkiliş',
    description: 'Məkanda 2 saatlıq çəkiliş, 25-30 emal olunmuş foto.',
  },

  {
    id: 'page-management',
    name: 'Səhifə İdarəetməsi',
    unit: 'ay',
    unitPrice: 90,
    tag: 'İdarəetmə',
    description: 'Paylaşımların yerləşdirilməsi, mesaj və şərhlərə cavab verilməsi.',
  },
  {
    id: 'ad-campaign',
    name: 'Reklam Kampaniyası',
    unit: 'kampaniya',
    unitPrice: 50,
    tag: 'İdarəetmə',
    // qeyd: reklam budcesi bura daxil deyil, musteri ozu odeyir
    description: 'Meta Ads-də kampaniyanın qurulması və hədəflənməsi. Reklam büdcəsi ayrıca.', 
  },
  {
    id: 'strategy',
    name: 'Kontent Strategiyası',
    unit: 'ay',
    unitPrice: 40,
    tag: 'Planlama',
    description: 'Aylıq paylaşım təqvimi və mövzu planı.', 
  },
]
