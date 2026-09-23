# Atel Digital

Atel Digital-in sayti. Istifadeci lazim olan SMM xidmetlerini secir, ayliq sayini yazir,
qiymet ozu hesablanir ve sifaris WhatsApp mesaji kimi hazirlanir.

React + TypeScript + Vite + Tailwind.

Canli: https://elvin649.github.io/atel-digital/

## Qurasdirma

```
npm install
cp .env.example .env
```

`.env` faylinda `VITE_WHATSAPP_NUMBER` deyisenine real nomreni yaz. Olke kodu ile, `+` isaresiz.
Meselen: `994557090107`

## Ise salmaq

```
npm run dev
```

Sonra brauzerde http://localhost:5173

## Komandalar

| komanda | ne edir |
| --- | --- |
| `npm run dev` | lokal server |
| `npm run lint` | eslint |
| `npm run typecheck` | tsc ile tip yoxlamasi |
| `npm test` | vitest |
| `npm run build` | tip yoxlamasi + production build |
| `npm run preview` | build-i lokal yoxlamaq |

## Fayllar

- `src/data/servicesData.ts` xidmetler, qiymetler ve `Service` tipi. Yeni xidmet burdan elave olunur.
- `src/components/` komponentler
- `src/utils/whatsapp.ts` WhatsApp mesajinin qurulmasi
- `src/utils/validation.ts` form validasiyasi (zod)
- `src/test/setup.ts` test qurasdirmasi
- `public/qaydalar.html`, `public/mexfilik.html` hüquqi sehifeler

## Testler

Vitest + Testing Library. Test fayllari yoxladiqlari kodun yaninda durur, `*.test.ts(x)`.

```
npm test
```

Nelər yoxlanilir: whatsapp mesajinin formati, zod schema-nin qebul/redd etdikleri,
ServiceCard-in duymeleri ve butov sifaris axini (sec, sayi artir, yekun mebleg, form acilir).

## CI / Deploy

`.github/workflows/ci.yml` her push ve pull request-de lint, typecheck, test ve build isledir.

`.github/workflows/deploy.yml` main-e push olanda saytı GitHub Pages-e yigir.
Build zamani `VITE_WHATSAPP_NUMBER` repo variable-indan goturulur.

## Qeydler

- Qiymetler AZN-dir, `servicesData.ts` icinde saxlanilir. Backend yoxdur.
- Secimler bazaya yazilmir, sadece state-de qalir.
- Sifaris formu heç yere post etmir, sadece wa.me linki acir.
- `vite.config.ts` icinde `base: './'` var, cunki Pages saytı alt qovluqda acir.
