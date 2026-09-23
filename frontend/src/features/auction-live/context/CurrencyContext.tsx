import { createContext, useCallback, useContext, useEffect, useState } from 'react';

export const SUPPORTED_CURRENCIES = ['USD', 'EUR', 'GBP', 'JPY'] as const;
export type SupportedCurrency = (typeof SUPPORTED_CURRENCIES)[number];

const FALLBACK_RATES: Record<string, number> = {
  USD: 1,
  EUR: 0.916,
  GBP: 0.785,
  JPY: 156.8,
};

interface CurrencyContextValue {
  displayCurrency: SupportedCurrency;
  setDisplayCurrency: (c: SupportedCurrency) => void;
  rates: Record<string, number>;
}

const CurrencyContext = createContext<CurrencyContextValue | null>(null);

export function CurrencyProvider({ children }: { children: React.ReactNode }) {
  const [displayCurrency, setDisplayCurrencyState] = useState<SupportedCurrency>(() => {
    const stored = localStorage.getItem('auctionhub_currency');
    return (SUPPORTED_CURRENCIES as readonly string[]).includes(stored ?? '')
      ? (stored as SupportedCurrency)
      : 'USD';
  });

  const [rates, setRates] = useState<Record<string, number>>(FALLBACK_RATES);

  useEffect(() => {
    let cancelled = false;

    async function fetchRates() {
      try {
        const res = await fetch(
          `/frankfurter/latest?from=USD&to=${SUPPORTED_CURRENCIES.filter((c) => c !== 'USD').join(',')}`,
        );
        if (!res.ok) return;
        const data = await res.json();
        if (!cancelled && data.rates) {
          setRates({ USD: 1, ...data.rates });
        }
      } catch {
        // keep fallback rates
      }
    }

    fetchRates();
    const id = setInterval(fetchRates, 60 * 60 * 1000);
    return () => {
      cancelled = true;
      clearInterval(id);
    };
  }, []);

  const setDisplayCurrency = useCallback((c: SupportedCurrency) => {
    if (!(SUPPORTED_CURRENCIES as readonly string[]).includes(c)) return;
    setDisplayCurrencyState(c);
    localStorage.setItem('auctionhub_currency', c);
  }, []);

  return (
    <CurrencyContext.Provider value={{ displayCurrency, setDisplayCurrency, rates }}>
      {children}
    </CurrencyContext.Provider>
  );
}

export function useCurrency(): CurrencyContextValue {
  const ctx = useContext(CurrencyContext);
  if (!ctx) throw new Error('useCurrency must be inside CurrencyProvider');
  return ctx;
}
