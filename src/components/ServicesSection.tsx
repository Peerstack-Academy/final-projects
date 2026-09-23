import { services } from "../data/servicesData";
import ServiceCard from "./ServiceCard";
import type { Service } from "../data/servicesData";

type Group = { tag: string; items: Service[] };

type Props = {
  quantities: Record<string, number>;
  onIncrement: (id: string) => void;
  onDecrement: (id: string) => void;
  onActivate: (id: string) => void;
};

// tag-a gore ayirmasam 9 dene sira alt alta qarisir
function groupThem(list: Service[]) {
  const out: Group[] = [];
  const tags: string[] = [];

  list.forEach((s) => {
    if (tags.indexOf(s.tag) === -1) {
      tags.push(s.tag);
      out.push({ tag: s.tag, items: [s] });
    } else {
      out[tags.indexOf(s.tag)].items.push(s);
    }
  });

  return out;
}

export default function ServicesSection({ quantities, onIncrement, onDecrement, onActivate }: Props) {
  const groups = groupThem(services);
  
  return (
    <section id="services" className="border-b border-line px-6 py-16 lg:px-8 lg:py-24">
      <div className="mx-auto max-w-5xl">
        <p className="eyebrow">Xidmətlər</p>
        <h2 className="mt-4 text-3xl font-black sm:text-4xl">Öz paketinizi qurun</h2>
        <p className="mt-4 max-w-lg text-mute">
          Xidmətin yanındakı «Seç» düyməsinə basın, sonra aylıq sayını tənzimləyin.
          Aşağıda ümumi məbləği görəcəksiniz.
        </p>

        <div className="mt-12 space-y-10">
          {groups.map((g) => (
            <div key={g.tag}>
              <h3 className="border-b border-ink pb-2 text-xs font-bold uppercase tracking-[0.14em] text-faint">{g.tag}</h3>

              {g.items.map((srv) => (
                <ServiceCard
                  key={srv.id}
                  service={srv}
                  quantity={quantities[srv.id] || 0}
                  onIncrement={onIncrement}
                  onDecrement={onDecrement}
                  onActivate={onActivate}
                />
              ))}
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
