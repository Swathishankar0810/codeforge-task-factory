/**
 * Inventory Service - Sample Node.js Repository
 * Manages SKU stocks, lookups, and basic deductions.
 */

class InventoryService {
  constructor() {
    this.stockLevels = new Map();
    this.itemMetadata = new Map();
  }

  addStock(sku, quantity) {
    if (quantity <= 0) {
      throw new Error("Quantity must be greater than zero");
    }
    const current = this.stockLevels.get(sku) || 0;
    this.stockLevels.set(sku, current + quantity);
    return this.stockLevels.get(sku);
  }

  getStock(sku) {
    return this.stockLevels.get(sku) || 0;
  }

  deductStock(sku, quantity) {
    if (quantity <= 0) {
      throw new Error("Quantity must be positive");
    }
    const current = this.getStock(sku);
    if (current < quantity) {
      return false;
    }
    this.stockLevels.set(sku, current - quantity);
    return true;
  }

  registerItem(sku, name, basePrice) {
    if (!sku || !name || basePrice < 0) {
      throw new Error("Invalid item parameters");
    }
    this.itemMetadata.set(sku, { sku, name, basePrice });
    return this.itemMetadata.get(sku);
  }

  getItem(sku) {
    return this.itemMetadata.get(sku) || null;
  }
}

module.exports = { InventoryService };
