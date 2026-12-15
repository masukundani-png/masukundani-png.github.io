# South African HR Configuration

## Defaults
- Country: ZA
- Currency: ZAR
- Locale: en-ZA
- Timezone: Africa/Johannesburg
- Date display: DD/MM/YYYY

## Configurable policy design
Do not hard-code statutory leave rules in UI components or one-off SQL expressions. Implement versioned policy rules with:
- leave category
- eligibility conditions
- accrual method
- accrual frequency
- entitlement quantity
- carry-over rules
- maximum balance
- waiting/qualifying period where lawful
- part-time and variable-hours handling
- effective start/end dates
- collective agreement / contract overrides
- rounding policy
- approval requirements

## Working-day calculations
- Organisation workweek and shift patterns must be configurable.
- Public holiday calendar must be versioned by country/year and reviewed.
- Exclude non-working days according to employee schedule and applicable policy.
- Support half-day and partial-day requests.
- Do not infer statutory entitlement from a generic one-size-fits-all calculation.

## Legal review topics
- Basic Conditions of Employment Act and amendments.
- Labour Relations Act and applicable collective agreements.
- Employment Equity Act and current regulations/targets where relevant.
- POPIA and operator/customer responsibilities.
- Contractual policies and industry-specific conditions.

This file is implementation guidance only. Verify current law and obtain specialist advice before production.
