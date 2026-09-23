import { describe, it, expect } from 'vitest'
import { contactSchema } from './validation'

const duzgun = { business: 'ABC Kafe', instagram: '@abckafe', note: '' }

describe('contactSchema', () => {
  it('duzgun melumati qebul edir', () => {
    expect(contactSchema.safeParse(duzgun).success).toBe(true)
  })

  it('bir herfli biznes adini redd edir', () => {
    expect(contactSchema.safeParse({ ...duzgun, business: 'A' }).success).toBe(false)
  })

  it('@ olmadan da instagram adi olar', () => {
    expect(contactSchema.safeParse({ ...duzgun, instagram: 'abckafe' }).success).toBe(true)
  })

  it('bosluqlu instagram adini redd edir', () => {
    expect(contactSchema.safeParse({ ...duzgun, instagram: 'abc kafe' }).success).toBe(false)
  })

  it('500 simvoldan uzun qeydi redd edir', () => {
    expect(contactSchema.safeParse({ ...duzgun, note: 'a'.repeat(501) }).success).toBe(false)
  })
})
