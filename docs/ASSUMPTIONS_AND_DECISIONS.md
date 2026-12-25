# Assumptions and decisions

- `legacy_pos` timestamps ending in Z are UTC and converted to Asia/Kolkata. `app` timestamps are IST-naive and localized as IST.
- City aliases and whitespace variants are normalized to Bengaluru, Mumbai, Gurugram and Hyderabad.
- Test orders are removed. Duplicate `order_id` rows are removed by keeping the first occurrence. Refund rows use distinct `-R` IDs and are not collapsed into delivered rows.
- Night is 00:00–03:59 IST; launch is 28 September 2026 00:00 IST.
- Delivered-order analysis includes `status=DELIVERED` only. Refund analysis uses separate negative refund rows.
- Net GMV equals delivered GMV plus negative refund GMV.
- Contribution margin follows `0.22*(GMV-discount)+delivery_fee-rider_cost-packaging`. Night-store cost is allocated across night orders. The project model includes enabled store-nights for the launch-through-observed-period window, including zero-order store-nights, divided across observed night orders.
- Store-nights with no city orders are included in the city-level fixed-cost numerator and allocated to the city's observed night orders.
- Duplicate rows removed refers to excess rows after the first occurrence of a duplicated `order_id`, not exact-row duplicates alone.
