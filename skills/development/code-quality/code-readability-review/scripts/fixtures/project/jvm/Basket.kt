package shop

/** A basket of line prices in cents. */
class Basket(private val prices: MutableList<Int>) {

    fun total(withTax: Boolean): Int {
        val sum = prices.sum()
        return if (withTax) sum * 119 / 100 else sum
    }

    /**
     * Removes every price above the limit.
     *
     * @param limit highest price kept, in cents
     * @param strict unused
     */
    fun trim(limit: Int) {
        prices.removeAll { it > limit }
    }

    /** Short summary for the order page. */
    fun describe(): String = "Basket of ${prices.size}: ${total(false)}"
}

private fun helper(data: List<Int>): Int = data.size
