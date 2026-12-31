# Side Business Launcher

An agent skill for people who want to start a side business. The agent asks three short question rounds, picks one business that fits your skills, time, money and goals, then builds a complete launch kit.

## What it makes

For one chosen business, the skill creates:

- `business-fit-brief.md` — the pick, a scored comparison of three options, first 10 customers, the first offer and a 72-hour test.
- `30-day-plan.md` — 30 daily actions with outputs and time estimates, weekly gates, budget, outreach scripts and a risk plan.
- `brand.md` — name, tagline, audience, voice, colors, fonts, logo brief and a name check list.
- `logo/` — primary, stacked, wordmark, mark and favicon SVGs, PNG previews and a preview page.
- `website/` — a working one-page site with real copy, offer, about, FAQ and a contact form.
- `README.md` — a map of the kit and a checklist to run before spending money.

## How it works

1. **Three question rounds.** The agent asks about your strengths, time and money goals, then reach and limits. It sends one round at a time.
2. **Choose one business.** It writes three candidates, filters hard limits, scores them with a weighted rubric and picks the best one.
3. **Build the kit.** It writes the plan and brand, runs the logo builder, fills in the website copy, then runs the kit checker.
4. **Check the kit.** `scripts/check_kit.py` checks required files, 30 days of rows, weekly time limits, weekday availability, U.S. public holidays, budget totals, local links and facts shared across files.

## Repository layout

```
side-business-launcher/
  SKILL.md                  the main workflow
  references/               question bank, idea bank, rubric, branding, logo and website, 30-day plan rules
  assets/                   fill-in templates and the website starter
  scripts/build_kit.py      builds the logo set and scaffolds the website
  scripts/check_kit.py      checks a finished kit
README.md
LICENSE
```

## Install

Copy the `side-business-launcher/` folder into your agent's skills folder. Keep `SKILL.md` at the top of that folder so the skill can find its references, assets and scripts.

If your agent can read skill repositories directly, point it at this repository and the `side-business-launcher` skill.

## Use the scripts by hand

Run the builder from the folder where you want `side-business-kit/` to appear:

```bash
python3 side-business-launcher/scripts/build_kit.py \
  --out "side-business-kit/my-business" \
  --name "My Business" \
  --tagline "A short promise." \
  --slug "my-business" \
  --email "hello@example.com" \
  --initials "MB" \
  --motif "spark" \
  --shape "rounded" \
  --font "friendly" \
  --primary "#1F4D3F" \
  --accent "#D9773F" \
  --paper "#FAF6EE" \
  --ink "#17211D"
```

Then fill in the kit markdown files and the website copy, and run the checker:

```bash
python3 side-business-launcher/scripts/check_kit.py --out side-business-kit/my-business
```

The scripts need Python 3. PNG logo previews also need `cairosvg`, `rsvg-convert`, `inkscape`, ImageMagick or macOS `sips`. Without one of those, the SVG files still work.

## What the checker covers

- Required files, leftover template tokens and valid logo SVGs.
- Day 1 to Day 30 rows, each with actions, done-when output and a time estimate.
- Weekly time totals against the plan's time budget.
- Work days against the plan's available days and times.
- In-person and official work against U.S. federal holidays.
- Budget totals: line items, table total, cash budget, fit brief and README.
- Business name, launch price, first-sale target, contact email and limited-offer wording across files.
- Local website links and assets, and placeholder text.

The holiday check uses U.S. federal holidays. Adjust the dates for other countries.

## Notes

- The skill never invents testimonials, demand data or income guarantees.
- Domain, social handle and trademark notes are labelled as unverified. Check them before buying.
- The kit is a launch plan, not legal, tax, financial or insurance advice.

## License

MIT. See `LICENSE`.
