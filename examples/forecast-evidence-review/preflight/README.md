# Check a forecast before review

This offline companion to the [evidence review guide](../README.md) checks a narrow question. Could an activity claim and its alternative both follow from their respective assumptions?

A fictional bike rental desk recorded 200 completed trips across 400 available bike days last April. The recovery scenario has 240 trips across 420 bike days. Trips grow 20%, but trips per bike day grow only 14.29%. A cheaper fare can also reduce contribution per trip while demand grows.

## Run the example

Use Python 3.10 or newer in this directory. No installation or network access is required.

```sh
python3 -I preflight.py register.json card.json 77d09b89568c2835e31218395e7be64ea591636f9824f5d055e45b332944b7f8
python3 -I test_preflight.py
```

The first command returns `REVIEW_ONLY` (exit 0), with center growth expressed as exact fractions. Invalid evidence or a mismatched digest returns `STOP` (exit 2). The second command checks both outcomes. A printed STOP is expected for deliberately broken examples. A failed expectation exits with an error.

## Inspect the inputs

- `register.json` specifies the scope, time windows, mandatory claims, observation history, conditional assumptions and thresholds. The source names and observations are fictional. Keep the original, dated register and its digest with an independent reviewer. A digest copied from a submission alongside its data cannot establish trust.
- `card.json` cites the two historical observations and declares the scenario calculations and tests. Each required claim needs a falsifier, a settlement rule and a reference marked as supporting that claim.
- Both periods use an exclusive end. Include a timezone on every timestamp. The latest eligible revision strictly before the cutoff wins. Ties stop review. A target-period input must be an already released subperiod observation.
- For each scenario the three rows are low, central and high. Register rows contain bookings, cancellations, available bike days, fare and variable cost per trip. Card rows contain completed trips, relative change in bike days and total contribution. This example assumes every uncancelled booking is fulfilled.
- Compute growth as `(new trips / prior trips) / (new bike days / prior bike days) - 1`. Pair low volume with high exposure and vice versa to check the full range. The weak case must stay at or below −10% and the recovery case at or above +5%. These illustrative boundaries are inclusive.

Try halving the exposure on the card and in both sets of scenario assumptions. The independently recorded historical denominator still rules out the substitution. The tests also cover reversed dates, stale revisions, placeholder claims, missing references and inconsistent calculations.

## Limits

The checker verifies arithmetic, timing and selected structural requirements. It cannot authenticate a source, detect every disguised duplicate, evaluate the meaning of prose, establish that a survey is representative, or choose between the scenarios. Reviewers must check the original evidence, missing observations, joint feasibility and whether the intermediate events actually distinguish the explanations. Keep outcomes separate until the forecast is sealed. Only a separate settlement can assess accuracy.
