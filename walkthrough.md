# King County MLR Studio — Walkthrough & Documentation

## Overview
The valuation engine input fields have been completely updated with **logical defaults**, **strict HTML5 input validation**, and **interactive dropdown selectors**.

---

## Field Specifications & Validation Rules

### 1. Integer-Only Fields (Whole Numbers)
- **`bedrooms`**: Input type `number`, `step="1"`, `min="1"`, default value **`3`**.
- **`bathrooms`**: Input type `number`, `step="0.25"`, `min="1"`, default value **`2.0`** (supports half/quarter baths).
- **`floors`**: Input type `number`, `step="0.5"`, `min="1"`, default value **`1.0`** (supports split levels).
- **`yr_built`**: Input type `number`, `step="1"`, `min="1800"`, `max="2026"`, default value **`1995`**.
- **`yr_renovated`**: Input type `number`, `step="1"`, `min="0"`, `max="2026"`, default value **`0`** (*0 = Never Renovated*).

### 2. Dropdown / Categorical Inputs
- **`waterfront`**: `<select>` dropdown menu:
  - `0`: No (Standard)
  - `1`: Yes (Waterfront)
- **`view`**: `<select>` dropdown rating menu:
  - `0 - None`, `1 - Fair`, `2 - Average`, `3 - Good`, `4 - Excellent`
- **`condition`**: `<select>` structural rating menu:
  - `1 - Poor`, `2 - Fair`, `3 - Average`, `4 - Good`, `5 - Very Good` (default `3`).

### 3. Continuous Numeric Fields
- **`sqft_living`**: Input type `number`, `step="10"`, `min="200"`, default **`2000` sq ft**.
- **`sqft_lot`**: Input type `number`, `step="50"`, `min="500"`, default **`7500` sq ft**.
- **`sqft_above`**: Input type `number`, `step="10"`, `min="200"`, default **`1800` sq ft**.
- **`sqft_basement`**: Input type `number`, `step="10"`, `min="0"`, default **`0` sq ft**.

---

## Live Access
- **Local Access URL**: [http://127.0.0.1:5000](http://127.0.0.1:5000)
- **Hard Refresh**: `Ctrl + F5`
