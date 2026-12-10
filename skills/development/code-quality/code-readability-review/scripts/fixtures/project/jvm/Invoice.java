package shop;

import java.util.List;

/** An invoice built from a basket. */
public class Invoice {

    public int amount(List<Integer> prices) {
        int sum = 0;
        for (int p : prices) {
            if (p > 0) {
                if (p < 100000) {
                    if (p % 2 == 0) {
                        if (p > 7) {
                            sum += p;
                        }
                    }
                }
            }
        }
        return sum;
    }

    /** Prints the invoice total for a basket with tax. */
    public String render(Basket basket) {
        // the total
        int total = basket.total(true);
        return "Total: " + total;
    }

    private int hidden() {
        return 42;
    }
}
