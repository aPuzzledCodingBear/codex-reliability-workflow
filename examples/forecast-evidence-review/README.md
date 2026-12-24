# How to challenge an operating forecast after a miss

A worked review pattern for independent design and acceptance reviewers. All fixture values are fictional. The review question is whether public evidence could have distinguished two business outcomes before release.

## Design review

1. Freeze the decision, issuer selection rule, exclusions, period, publication cutoff with zone, and first release that could settle each claim. Record the elapsed share of the period. Separate partial-period inference from a forecast made before operations began.
2. Trace the customer, payer, channel, competitors, policy, suppliers, capacity, financing and delivery dates. Follow a unit through order, cancellation, fulfillment, revenue allocation, variable cost, overhead, collection and investment. Mark which links are observed, bounded, assumed or missing.
3. Write two plausible accounts of the same observed total. For instance, a larger basket can hide lost buyers. A free upgrade may displace a purchase. A new location may cannibalize sales. Check whether the old business alone would already trip the proposed alarm.
4. Specify an observable that separates the accounts. Obtain eligible population, paid share, prior-product substitution, matched exposure time and a comparison group before claiming a net effect. Document rival shocks and pre-trends. If the explanations still overlap, give the break-even input and name the missing observation.
5. Reconcile each historical cash line in its original vintage. Vary one line at a time, then run intact seasonal combinations. Stress payment calendars separately. Record gross purchases, disposals, commitments, settlements and remaining authority separately. Keep restatements visible.

## Acceptance review

An independent reader reconstructs the original evidence and checks the cutoff before forecasts are sealed. Hash the inputs and predictions separately. A second reader retrieves settlement only after the seal. Preserve first releases, later revisions, failed calls and any contamination separately.

Freeze a denominator covering demand, price, fulfillment, sales, cost, operating profit and cash. Record all calls, abstentions, unavailable outcomes and misses. Report hits per scheduled claim and per resolved call together. Fix interval width limits, neutral bands and mandatory claims before testing. Require an intermediate business observation beyond guidance and an inactive-period test. Compare seasonality, management guidance and the earlier procedure on common definitions and dates. Record missing comparisons. Test the revision on untouched periods before claiming transfer. A repaired accounting identity cannot establish prediction quality.

### Evidence card

| Field | What to save |
|---|---|
| Vintage | Original URL, release time, version, table, units, retrieval time and digest |
| Exposure | Who pays, eligible population, timing, substitutions and comparator |
| Claim | Endpoint, direction, band, rival, reversal threshold and decision consequence |
| Verification | Independent source, earliest settlement, missing-data rule and result |
| Review | Leakage, contrary evidence, disagreements, unresolved risks and next test |

### Public source examples

Use [EDGAR](https://www.sec.gov/edgar/search/) for original filing versions. A [February 13, 2026 price release](https://www.bls.gov/news.release/archives/cpi_02132026.htm) measures consumer prices. A [January 30, 2026 inventory release](https://www.nass.usda.gov/Newsroom/2026/01-30-2026.php) measures supply. Neither establishes an individual firm's contract price, volume or lag. Check original publication time before eligibility.

Run `python3 -I counterexamples.py` in this directory. The checks demonstrate observational ambiguity, timing risk and the cost of withholding calls. They use no company data and make no prediction. Verify file integrity with `shasum -a 256 -c public.sha256`.
