import type { SelectedService } from "../data/servicesData";

type OrderInput = {
  business?: string;
  instagram?: string;
  note?: string;
  selectedServices: SelectedService[];
  total: number;
};

const WHATSAPP_NUMBER = import.meta.env.VITE_WHATSAPP_NUMBER || "";

export function buildWhatsappUrl({ business, instagram, note, selectedServices, total }: OrderInput) {
  let text = "Atel Digital sifariş sorğusu\n\n";
  
  if (business) {
    text += "Biznes: " + business + "\n";
  }
  if (instagram) {
    text += "Instagram: " + instagram + "\n";
  }
  
  text += "\nSeçilən xidmətlər:\n";
  
  selectedServices.forEach((s) => {
    text += "- " + s.name + ": " + s.quantity + " " + s.unit + " (" + s.quantity * s.unitPrice + " AZN)\n";
  });
  
  text += "\nYekun: " + total + " AZN";
  
  if (note) {
    text += "\n\nQeyd:\n" + note;
  }
  
  return "https://wa.me/" + WHATSAPP_NUMBER + "?text=" + encodeURIComponent(text);
}
