import { createContext, useCallback, useContext, useEffect, useState } from 'react';

type Theme = 'light' | 'dark';

const LIGHT: Record<string, string> = {
  '--paper': '#F2EFE8',
  '--surface': '#FFFFFF',
  '--surface-2': '#FAF7F1',
  '--ink': '#1B1916',
  '--ink-2': '#56504A',
  '--ink-3': '#938C82',
  '--line': '#E5DFD4',
  '--accent': '#7A2E2A',
  '--accent-bg': '#F3E3E0',
  '--live': '#1C7A4D',
  '--live-bg': '#E0F0E7',
  '--sched': '#9A6B12',
  '--sched-bg': '#F6EBD4',
  '--ended': '#7C756B',
  '--ended-bg': '#ECE7DE',
  '--down': '#B23B3B',
  '--shadow': 'rgba(27,25,22,.07)',
};

const DARK: Record<string, string> = {
  '--paper': '#0C0D10',
  '--surface': '#15171C',
  '--surface-2': '#1B1E25',
  '--ink': '#ECEAE3',
  '--ink-2': '#A29D93',
  '--ink-3': '#6B675F',
  '--line': '#272B33',
  '--accent': '#E0A33E',
  '--accent-bg': '#2A2008',
  '--live': '#3FD183',
  '--live-bg': '#0E2B1E',
  '--sched': '#E0A33E',
  '--sched-bg': '#2A2008',
  '--ended': '#7E796F',
  '--ended-bg': '#20232A',
  '--down': '#FF6B6B',
  '--shadow': 'rgba(0,0,0,.5)',
};

interface ThemeContextValue {
  theme: Theme;
  vars: Record<string, string>;
  setTheme: (t: Theme) => void;
}

const ThemeContext = createContext<ThemeContextValue | null>(null);

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [theme, setThemeState] = useState<Theme>(() => {
    return (localStorage.getItem('auctionhub_theme') as Theme) ?? 'light';
  });

  const vars = theme === 'dark' ? DARK : LIGHT;

  useEffect(() => {
    const root = document.documentElement;
    const map = theme === 'dark' ? DARK : LIGHT;
    Object.entries(map).forEach(([k, v]) => root.style.setProperty(k, v));
    localStorage.setItem('auctionhub_theme', theme);
  }, [theme]);

  const setTheme = useCallback((t: Theme) => setThemeState(t), []);

  return (
    <ThemeContext.Provider value={{ theme, vars, setTheme }}>
      {children}
    </ThemeContext.Provider>
  );
}

export function useTheme(): ThemeContextValue {
  const ctx = useContext(ThemeContext);
  if (!ctx) throw new Error('useTheme must be inside ThemeProvider');
  return ctx;
}
