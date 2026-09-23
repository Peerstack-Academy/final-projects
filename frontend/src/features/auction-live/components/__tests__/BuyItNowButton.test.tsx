import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import BuyItNowButton from '../BuyItNowButton';

vi.mock('../../context/CurrencyContext', () => ({
  useCurrency: () => ({
    displayCurrency: 'USD',
    rates: { USD: 1, EUR: 0.916, GBP: 0.785, JPY: 156.8 },
  }),
}));

const PRICE = { amount: '219000.00', currency: 'USD' };

describe('BuyItNowButton', () => {
  it('renders nothing when canBuyItNow is false', () => {
    const { container } = render(
      <BuyItNowButton canBuyItNow={false} price={PRICE} onBuy={vi.fn()} pending={false} />,
    );
    expect(container.firstChild).toBeNull();
  });

  it('renders Buy now button when canBuyItNow is true', () => {
    render(
      <BuyItNowButton canBuyItNow={true} price={PRICE} onBuy={vi.fn()} pending={false} />,
    );
    expect(screen.getByRole('button', { name: 'Buy now' })).toBeInTheDocument();
  });

  it('transitions to Confirm on first click', async () => {
    const user = userEvent.setup();
    render(
      <BuyItNowButton canBuyItNow={true} price={PRICE} onBuy={vi.fn()} pending={false} />,
    );
    await user.click(screen.getByRole('button', { name: 'Buy now' }));
    expect(screen.getByRole('button', { name: 'Confirm' })).toBeInTheDocument();
  });

  it('calls onBuy on second click (Confirm)', async () => {
    const onBuy = vi.fn().mockResolvedValue(undefined);
    const user = userEvent.setup();
    render(
      <BuyItNowButton canBuyItNow={true} price={PRICE} onBuy={onBuy} pending={false} />,
    );
    await user.click(screen.getByRole('button', { name: 'Buy now' }));
    await user.click(screen.getByRole('button', { name: 'Confirm' }));
    expect(onBuy).toHaveBeenCalledOnce();
  });

  it('shows Processing and disables button when pending', () => {
    render(
      <BuyItNowButton canBuyItNow={true} price={PRICE} onBuy={vi.fn()} pending={true} />,
    );
    const btn = screen.getByRole('button', { name: 'Processing…' });
    expect(btn).toBeDisabled();
  });

  it('displays the formatted price', () => {
    render(
      <BuyItNowButton canBuyItNow={true} price={PRICE} onBuy={vi.fn()} pending={false} />,
    );
    expect(screen.getByText('$219,000')).toBeInTheDocument();
  });
});
