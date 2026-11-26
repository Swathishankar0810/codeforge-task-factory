/**
 * Baseline test suite for Inventory Service using built-in node:test
 */
const { test } = require('node:test');
const assert = require('node:assert');
const { InventoryService } = require('../src/inventory_service');

test('baseline: should deduct stock when sufficient inventory exists', () => {
  const inv = new InventoryService();
  inv.addStock('SKU-101', 50);
  const ok = inv.deductStock('SKU-101', 10);
  assert.strictEqual(ok, true);
  assert.strictEqual(inv.getStock('SKU-101'), 40);
});

test('baseline: should register item and retrieve metadata', () => {
  const inv = new InventoryService();
  inv.registerItem('SKU-202', 'Wireless Keyboard', 49.99);
  const item = inv.getItem('SKU-202');
  assert.strictEqual(item.name, 'Wireless Keyboard');
  assert.strictEqual(item.basePrice, 49.99);
});
