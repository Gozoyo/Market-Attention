# Technical amendments before performance

2026-12-08. No native performance was observed before these changes.

1. Local quality contract review found latest-invalid-assets resurrection and accepting unsupported six-month balance fields. Both fixed;24 independent tests passed.
2. Independent selection review requested recording all-invalid candidate pools; audit rows now include them. Financial selection is unchanged.
3. Source history is sorted before binary lookup, duplicate history timestamps fail, and unavailable/stale/empty source categories are recorded.
4. First full collector stopped at2012-02-01 because the497 SPY constituents had missing ETF weights. A targeted2011-09–2012-06 probe confirmed member SIDs existed; all497 weights were `None` on the2012-01-25 history index. Membership does not require a known ETF percentage; accept missing weights, exclude explicit nonpositive weights. The portfolio still derives its own DV/EW/EN money budgets.
5. That same history index held records with Time/LastUpdate2011-12-30 and EndTime2011-12-31. Source age now uses the actual constituent EndTime; the wrapper history observation must also precede the7day cutoff. Mixed source dates fail. This prevents forward-carried observations masquerading as fresh source files. Original7day lag and62day maximum age remain unchanged. Member lists are provider-returned lists; completeness is not independently guaranteed.
6. Deterministic slot ties are now ordered by ETF ticker (ascending on removal, descending on addition), because the new taxonomy has no original Morningstar integer ordering. No claim of exact old-sector tie identity.
7. Native stock subscriptions reconstruct the original SID and assert identity. Delisting warnings remove the name from the target book and trigger liquidation on the next daily decision; corporate actions and all fills remain in the account ledger. There is no new predictive exit parameter.

Per-ETF checkpoints retain raw member lists only inside QC. Resume uses exactly the same source-date contract. No tuning period has been expanded.
