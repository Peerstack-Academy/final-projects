import { z } from 'zod'

export const contactSchema = z.object({
  business: z.string().trim().min(2, 'Biznes adını daxil edin').max(80, 'Ad çox uzundur'),

  instagram: z
    .string()
    .trim() 
    .min(2, 'Instagram hesabını daxil edin')
    .max(40, 'Çox uzundur')
    // @ ile ve ya @ olmadan yazila biler
    .refine((v) => v.startsWith('@') || /^[a-zA-Z0-9._]+$/.test(v), {
      message: 'Düzgün Instagram istifadəçi adı yazın', 
    }),

  note: z.string().trim().max(500, 'Qeyd 500 simvoldan çox ola bilməz').optional().or(z.literal('')),
})

export type ContactForm = z.infer<typeof contactSchema>
