/** Items a customer is about to buy. */
export class Cart {
  private items: number[] = [];

  /**
   * Price of all items with tax.
   * @param taxPercent tax in whole percent
   */
  total(taxPercent: number): number {
    if (this.items.length === 0) {
      return 0;
    }
    return this.items.reduce((a, b) => a + b, 0) * (1 + taxPercent / 100);
  }

  clear(): void {
    this.items = [];
  }

  private audit(): void {}
}

export const formatPrice = (cents: number): string => `${cents / 100} {`;

export function parsePrice(text: string): number {
  return Number(text) * 100;
}

function internalOnly(): void {}
