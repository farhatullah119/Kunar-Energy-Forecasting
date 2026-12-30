# Kunar Household Electricity Survey (draft)

Status: draft. Get supervisor/ethics approval and local permission first, then pilot
with 20-30 households and revise. Pilot answers are not part of the final sample.

## Consent (read aloud)
"This university study asks about household electricity use. It takes about 15 minutes.
We do not record your name, phone number or exact address. Taking part is voluntary;
you may skip any question or stop at any time. Do you agree?"  Yes / No (if No, stop)

Only adults (18+) answer. Translate into Pashto and check the translation back.

## Questions (columns are in data/survey/survey_template.csv)
1. District; urban or rural
2. Household size
3. Electricity access: yes / no
4. Sources: grid / solar / generator / battery only / other (more than one allowed)
5. Average supply hours per day in the last 7 days
6. Solar panel capacity (W), read from the label if possible
7. Battery capacity (Ah) and voltage (V)
8. For each appliance (bulb, fan, TV, refrigerator, water pump, iron, phone charger,
   other): number, power (W), hours used per day, season
9. Electricity spending last month (AFN)
10. Metered consumption (kWh) from a bill or meter, with the billing period
11. Month of interview

## Sample size
Cochran formula, 95% confidence, 5% margin of error, p = 0.5:
n0 = 1.96^2 x 0.5 x 0.5 / 0.05^2 = 385
Design effect 1.5 (assumed, because households are sampled in village clusters): 578
Allow 10% non-response: 578 / 0.9 = 643 households.
If 643 is not feasible, state the larger margin of error you actually achieve.
This margin applies to province-level proportions, not to each district.

## Sampling
1. Stratify by district; allocate households in proportion to official population
   figures (to be obtained and cited).
2. Randomly select villages in each district.
3. Select households at a fixed interval from a random start.

## Limitation
The survey describes demand at the time of interview (one season). It is NOT a
2015-2025 demand history.
