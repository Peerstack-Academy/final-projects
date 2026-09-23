import { Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider } from '@/features/auction-live/context/ThemeContext';
import { CurrencyProvider } from '@/features/auction-live/context/CurrencyContext';
import { ToastProvider } from '@/shared/context/ToastContext';
import AuctionLivePage from '@/features/auction-live/AuctionLivePage';
import AuthPage from '@/features/auth/AuthPage';

export default function App() {
  return (
    <ThemeProvider>
      <CurrencyProvider>
        <ToastProvider>
          <Routes>
            <Route path="/auctions/:auctionId" element={<AuctionLivePage />} />
            <Route path="/login" element={<AuthPage />} />
            <Route path="/" element={<Navigate to="/auctions/1" replace />} />
          </Routes>
        </ToastProvider>
      </CurrencyProvider>
    </ThemeProvider>
  );
}
