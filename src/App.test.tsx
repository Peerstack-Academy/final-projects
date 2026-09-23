import { describe, it, expect } from 'vitest'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import App from './App'

// xulasedeki yekun mebleg blokunu tapir. kartlarin oz ara mebleqi ile
// qarismasin deye axtarisi bu blokun icine daraldiram
function yekunBloku() {
  const basliq = screen.getByText('Yekun məbləğ')
  return basliq.parentElement as HTMLElement
}

function secDuymeleri() {
  return screen.getAllByRole('button', { name: 'Seç' })
}

describe('sifaris axini', () => {
  it('evvelce xulase bosdur', () => {
    render(<App />)
    expect(screen.getByText(/Hələ heç nə seçilməyib/)).toBeInTheDocument()
    expect(within(yekunBloku()).getByText('0 AZN')).toBeInTheDocument()
  })

  it('xidmet secilende asagidaki panel cixir', async () => {
    const user = userEvent.setup()
    render(<App />)

    await user.click(secDuymeleri()[0])

    expect(screen.getByText('1 xidmət seçilib')).toBeInTheDocument()
    expect(screen.queryByText(/Hələ heç nə seçilməyib/)).toBeNull()
  })

  it('say artdiqca yekun mebleg duzgun hesablanir', async () => {
    const user = userEvent.setup()
    render(<App />)

    // siyahida ilk xidmet Post Dizayni, 5 AZN
    await user.click(secDuymeleri()[0])
    await user.click(screen.getByRole('button', { name: 'artir' }))
    await user.click(screen.getByRole('button', { name: 'artir' }))

    expect(within(yekunBloku()).getByText('15 AZN')).toBeInTheDocument()
  })
  
  it('iki ferqli xidmetin mebleqi toplanir', async () => {
    const user = userEvent.setup()
    render(<App />)

    await user.click(secDuymeleri()[0])   // Post Dizayni, 5
    await user.click(secDuymeleri()[0])   // novbeti Story Dizayni, 3

    expect(screen.getByText('2 xidmət seçilib')).toBeInTheDocument()
    expect(within(yekunBloku()).getByText('8 AZN')).toBeInTheDocument()
  })

  it('sayi sifira endirende panel yox olur', async () => {
    const user = userEvent.setup()
    render(<App />)

    await user.click(secDuymeleri()[0])
    await user.click(screen.getByRole('button', { name: 'azalt' }))

    expect(screen.queryByText(/xidmət seçilib/)).toBeNull()
    expect(screen.getByText(/Hələ heç nə seçilməyib/)).toBeInTheDocument()
  })

  it('sifaris duymesi elaqe formunu acir', async () => {
    const user = userEvent.setup()
    render(<App />)

    await user.click(secDuymeleri()[0])
    await user.click(screen.getByRole('button', { name: 'Sifarişi göndər' }))

    expect(screen.getByRole('dialog')).toBeInTheDocument()
    expect(screen.getByPlaceholderText(/ABC Restaurant/)).toBeInTheDocument()
  })
})
