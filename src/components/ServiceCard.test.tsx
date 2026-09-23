import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import ServiceCard from './ServiceCard'
import type { Service } from '../data/servicesData'

const xidmet: Service = {
  id: 'post-design',
  name: 'Post Dizaynı',
  unit: 'ədəd',
  unitPrice: 5,
  tag: 'Vizual kontent',
  description: 'Instagram ucun statik post dizayni.',
}

function ciz(quantity: number) {
  const props = {
    service: xidmet,
    quantity,
    onIncrement: vi.fn(),
    onDecrement: vi.fn(),
    onActivate: vi.fn(),
  }
  render(<ServiceCard {...props} />)
  return props
}

describe('ServiceCard', () => {
  it('ad, tesvir ve vahid qiymeti gosterir', () => {
    ciz(0)
    expect(screen.getByText('Post Dizaynı')).toBeInTheDocument()
    expect(screen.getByText(/statik post dizayni/)).toBeInTheDocument()
    expect(screen.getByText(/5 AZN \/ ədəd/)).toBeInTheDocument()
  })

  it('secilmeyibse Sec duymesi cixir', () => {
    ciz(0)
    expect(screen.getByRole('button', { name: 'Seç' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'artir' })).toBeNull()
  })

  it('Sec-e basanda onActivate id ile cagirilir', async () => {
    const user = userEvent.setup()
    const props = ciz(0)
    await user.click(screen.getByRole('button', { name: 'Seç' }))
    expect(props.onActivate).toHaveBeenCalledWith('post-design')
  })
  
  it('secilibse say ve ara mebleg gorunur', () => {
    ciz(3)
    expect(screen.getByText('3')).toBeInTheDocument()
    expect(screen.getByText('15 AZN')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Seç' })).toBeNull()
  })

  it('arti ve minus duymeleri oz handler-lerini cagirir', async () => {
    const user = userEvent.setup()
    const props = ciz(2)
    await user.click(screen.getByRole('button', { name: 'artir' }))
    await user.click(screen.getByRole('button', { name: 'azalt' }))
    expect(props.onIncrement).toHaveBeenCalledWith('post-design')
    expect(props.onDecrement).toHaveBeenCalledWith('post-design')
  })
})
