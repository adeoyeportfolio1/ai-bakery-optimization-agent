-- ============================================================
-- STAGE 2 — THE WALK-IN COOLER
-- Lab 2.1: SQLite Schema for Crumb & Craft Bakery
-- ============================================================

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS products (
    product_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name               TEXT NOT NULL UNIQUE,
    selling_price      REAL NOT NULL,
    unit_cost          REAL NOT NULL,
    allergens          TEXT,
    max_daily_capacity INTEGER DEFAULT 200,
    prep_time_hours    INTEGER DEFAULT 2,
    shelf_life_days    INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS sales (
    sale_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    date         TEXT NOT NULL,
    product_id   INTEGER NOT NULL,
    units_baked  INTEGER NOT NULL,
    units_sold   INTEGER NOT NULL,
    weather      TEXT,
    local_event  TEXT,
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE IF NOT EXISTS waste (
    waste_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    date         TEXT NOT NULL,
    product_id   INTEGER NOT NULL,
    units_wasted INTEGER NOT NULL,
    cost_lost    REAL NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE INDEX IF NOT EXISTS idx_sales_date ON sales(date);
CREATE INDEX IF NOT EXISTS idx_sales_product ON sales(product_id);
CREATE INDEX IF NOT EXISTS idx_waste_date ON waste(date);# placeholder
