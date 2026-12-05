package com.example.shop;

import java.util.List;
import java.util.Map;

/** Items a customer is about to buy. Not thread-safe. */
public class Cart {
    private final List<Integer> items;

    public Cart(List<Integer> items) {
        this.items = items;
    }

    /**
     * Price of all items with tax.
     *
     * @param taxPercent tax in whole percent.
     */
    @Deprecated
    public int total(int taxPercent, Map<String, Integer> discounts) {
        if (items.isEmpty()) {
            return 0;
        }
        return items.stream().mapToInt(i -> i).sum() * (100 + taxPercent) / 100;
    }

    public void clear() {
        items.clear();
    }

    private void audit() {}
}
