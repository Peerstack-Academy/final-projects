import { useState } from 'react'
import { services, type SelectedService } from './data/servicesData'
import Navbar from './components/Navbar'
import Hero from './components/Hero'
import ServicesSection from './components/ServicesSection'
import OrderSummary from './components/OrderSummary'
import StickyCta from './components/StickyCta'
import ContactModal from './components/ContactModal'
import AboutSection from './components/AboutSection'
import HowItWorks from './components/HowItWorks'
import Footer from './components/Footer'

export default function App() {

  // formati: { xidmetId: say }
  const [quantities, setQuantities] = useState<Record<string, number>>({})
  const [modalOpen, setModalOpen] = useState(false)

  function handleActivate(id: string) {
    setQuantities((prev) => ({ ...prev, [id]: 1 }))
  }
  
  function handleIncrement(id: string) {
    setQuantities((prev) => ({ ...prev, [id]: (prev[id] || 0) + 1 }))
  }
  
  
  function handleDecrement(id: string) {
    setQuantities((prev) => {
      const n = (prev[id] || 0) - 1
      if (n < 0) {
        return prev
      }
      return { ...prev, [id]: n }
    })
  }

  // secilmis xidmetleri yigiram, sayi 0 olanlari atiram
  const selected: SelectedService[] = []
  services.forEach((s) => {
    if (quantities[s.id] > 0) {
      selected.push({ ...s, quantity: quantities[s.id] })
    }
  })

  let total = 0
  for (let i = 0; i < selected.length; i++) {
    total = total + selected[i].quantity * selected[i].unitPrice
  }

  // console.log('secilen', selected, total)
  
  return (
    <div className="pb-20">
      <Navbar />
      <Hero />
      <ServicesSection 
        quantities={quantities}
        onIncrement={handleIncrement}
        onDecrement={handleDecrement}
        onActivate={handleActivate}
      />
      <OrderSummary selectedServices={selected} total={total} onOpenContact={() => setModalOpen(true)} />
      
      <HowItWorks />
      <AboutSection />
      <Footer />
      
      <StickyCta total={total} itemCount={selected.length} onOpenContact={() => setModalOpen(true)} />
      <ContactModal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        selectedServices={selected}
        total={total}
      />
    </div>
  )
}
