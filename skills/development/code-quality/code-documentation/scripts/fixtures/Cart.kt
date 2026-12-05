package com.example.shop

/** Items a customer is about to buy. Not thread-safe. */
class Cart(private val items: MutableList<Int> = mutableListOf()) {

    /**
     * Price of all items with tax.
     *
     * @param taxPercent tax in whole percent.
     * @param currency left over from an older version.
     */
    fun total(taxPercent: Int, onDone: (Int) -> Unit = {}): Int {
        val sum = items.sum() // "class Fake {" in a comment is ignored
        fun local() = sum
        return local() * (100 + taxPercent) / 100
    }

    fun clear() {
        items.clear()
    }

    private fun audit() {}

    override fun toString(): String = "Cart { ${items.size} }"
}

private class Hidden {
    fun notReported() {}
}
