/** Formats a price in cents as euros with two decimals. */
export function formatPrice(cents: number): string {
  return (cents / 100).toFixed(2) + " EUR";
}

export function shippingCost(cents: number, express: boolean): number {
  if (express) {
    return 1490;
  }
  return cents > 5000 ? 0 : 490;
}

export class BasketView {
  /** Renders one line of the basket, with its formatted price. */
  line(name: string, cents: number): string {
    return name + ": " + formatPrice(cents);
  }

  refresh = (cents: number): string => {
    return formatPrice(cents);
  };
}

function internalOnly(): number {
  return shippingCost(100, false);
}
