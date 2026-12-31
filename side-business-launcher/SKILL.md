---
name: side-business-launcher
description: Guides a user from "I want to make extra money" to a launched side business. Asks a short set of questions, recommends a specific business that fits the user's skills, time, budget and goals, then creates a complete launch kit: a detailed 30-day action plan, business name and tagline, logo files, and a starter website. Use this skill whenever the user wants to start a side business, earn extra income, find a business idea, launch a side hustle, validate an idea, or get a 30-day plan, business name, logo, or website for a new venture, even if they only mention one part. Also use when the user shares a rough idea and wants help choosing, naming, branding and launching it.
---

# Side Business Launcher

Turn a short conversation into a usable launch kit. The user should finish with one clear business, one clear first offer, and files they can actually use this week.

## What the kit contains

Create the kit in `side-business-kit/<slug>/` inside the user's working directory:

- `business-fit-brief.md` — the chosen business, why it fits, the first offer, simple unit economics, and two back-up ideas.
- `30-day-plan.md` — 30 daily entries with actions, outputs, time estimates, budget, metrics, and outreach scripts.
- `brand.md` — business name, tagline, positioning, voice, colors, fonts, naming shortlist, and logo concept.
- `logo/` — primary, stacked, wordmark, mark and favicon SVGs, PNG previews when a renderer is available, and a preview page.
- `website/` — a working single-page launch site with real copy, offer, about, FAQ, contact form, and brand assets.
- `README.md` — a short map of the kit, how to view the site, and what to verify before spending money.

If the user asks for only one piece, deliver that piece well. If they have no business chosen yet, choose one first, because the name, logo, plan and website all depend on it.

## 1. Read the user first

Check what the user already told you before asking anything.

- If the user already gave enough detail about skills, time, budget and goals, skip the matching questions and move to selection. Do not re-ask facts they already shared.
- If the user has an existing idea, evaluate it with the same rubric, alongside two alternatives. Do not ignore it and push a different idea.
- If the user says "just decide for me" or the context is non-interactive (automation, a test run, a single-shot request), state your assumptions and complete the kit. Mark each assumption clearly in the fit brief.
- If the user asks for a business that is illegal, deceptive, or harmful, do not build it. Offer a legal alternative that uses the same skills.

Default to finishing the whole kit after the question rounds. The user should not need to approve each step. A side business is personal, so include the name shortlist and two back-up ideas in the files, but pick a clear recommendation and keep going. Only stop early for a real blocker, such as a missing tool you need or a hard constraint that makes every candidate unsafe.

## 2. Ask the questions

Use a structured question tool if one is available (for example, `ask_questions`). Send one round at a time, wait for the answers, then send the next round. Use 4–7 questions per round and allow free text. Do not mark an option as "recommended"; that biases the answers.

If no question tool is available, send the round as a numbered list in chat. Tell the user they can answer briefly, skip a question, or type "you decide".

Read `references/question-bank.md` for the exact three rounds. The rounds are:

1. **You and your strengths** — existing idea, skills, work they enjoy, delivery style.
2. **Time, money and goals** — weekly hours, safe start-up budget, 90-day income goal, what matters most in the first 30 days.
3. **Reach and constraints** — who they can reach, tools and credentials, hard limits, available days and times, customer location, brand feel, contact email.

After each round, adapt. If an answer opens a major branch (for example, they have no money and only three hours a week, or they cannot take phone calls), ask one short follow-up in the next round. Do not turn the intake into an interrogation. Keep the available days and times from Round 3 in the fit brief and plan, and do not put tasks on days the user cannot work.

If the user gives very short answers, do not re-ask the same question. Make a reasonable assumption from what they said and record it in the fit brief. Never invent personal facts as if the user told you.

## 3. Choose one business

Read `references/business-ideas.md` and `references/selection-rubric.md`.

1. Generate **three candidate businesses**. Include the user's own idea if they gave one. Use a mix: one that uses their strongest existing skill, one that fits their reach and fastest-sale goal, and one that stretches toward their longer-term goal.
2. Filter out any candidate that breaks a hard limit (budget, hours, no weekends, no calls, no inventory, legal or permit needs they cannot meet in 30 days).
3. Score the three candidates with the weighted rubric. Use honest numbers tied to the user's answers, not a score that makes a pre-chosen idea win.
4. Pick the highest score. If two scores are within 0.3 points, choose the one that best fits the Round 2 priority and the user's hard limits; for example, a product that fits 3 hours a week can beat a faster service that will not scale inside those hours. If still tied, choose the faster realistic path to a first paid sale, then the lower start-up cost.
5. Write `business-fit-brief.md` using `assets/fit-brief-template.md`. It must include the first 10 customers, a first offer, a price with simple unit economics, a 72-hour validation test, two back-up ideas, assumptions and risks.

If the user's existing idea scores low, say so kindly and still show how it could be tested cheaply. Do not simply agree with a weak idea to be nice. If it scores well, keep it.

Never invent market statistics, search volume, or demand numbers. If you use outside data, verify it with a current web search and include the source and date. Otherwise label the number as an estimate or assumption.

## 4. Create the name and brand

Read `references/naming-and-brand.md`.

Generate 10 candidate names using different patterns, shortlist three, and check them where you can. Use web search for obvious conflicts and domain signals when web tools are available. Do not claim a domain, handle, or trademark is available unless you checked the current source. Always tell the user to verify at a registrar and with a trademark search before buying.

Pick the strongest name, then write `brand.md` with the tagline, one-line pitch, audience, promise, personality, voice, colors, fonts, logo concept, and the three-name shortlist. Choose colors and a font style that fit the brand feel from Round 3. The logo and website use those same choices.

Keep the name easy to say and spell over the phone. If a name needs a long explanation of how to spell it, it is a weak launch name.

## 5. Build the logo

Read `references/logo-and-website.md` before designing.

1. Write a short logo brief in `brand.md`: personality words, audience, promise, mark idea, palette and font style.
2. Run the kit builder from the user's working directory. Resolve `SKILL_DIR` to the folder that contains this `SKILL.md`:

   ```bash
   python3 "$SKILL_DIR/scripts/build_kit.py" \
     --out "side-business-kit/<slug>" \
     --name "<Business Name>" \
     --tagline "<Tagline>" \
     --slug "<slug>" \
     --email "<contact email or placeholder>" \
     --initials "<1–2 letters>" \
     --motif "<dot|spark|leaf|sun|bolt|peak|ring|none>" \
     --shape "<rounded|circle|arch|hex|square>" \
     --font "<editorial|modern|friendly|classic|tech>" \
     --primary "<#hex>" --accent "<#hex>" --paper "<#hex>" --ink "<#hex>"
   ```

   This creates the logo files, exports PNG previews when a renderer is available, and scaffolds the website with the brand colors and logo assets. If the kit already exists, it updates the logo and copies the latest logo assets to the website, but does not overwrite an edited website.
3. Check the generated logo. The mark should read at 32 px, the monogram should not clip, and the tagline should not overflow. Change the shape, motif, font, initials or palette and re-run with `--force-logo` if needed. If a custom pictorial mark fits the business much better than a monogram, you may hand-author a simple SVG mark using the same palette and layout. Keep it to a few bold shapes and test it at small size.
4. If an image generation tool is available, you may use it for concept exploration or a pictorial mark. Do not ship an image-generated logo as the only file: image models misspell text and do not produce clean vectors. The final kit needs crisp SVG files, and the business name in the logo must be spelled correctly.
5. Use `logo/logo-preview.html` to review all variants and palette swatches.

## 6. Build the website

Use the scaffold in `website/` from the starter. The starter is a real, responsive page, not a mock-up. Replace every `{{PLACEHOLDER}}` and write copy for the chosen business. Read the website section of `references/logo-and-website.md` for the copy formulas and QA list.

- Make the hero specific: name the outcome, the audience and the next step. "Dog walks that fit your shift schedule" is better than "Welcome to our website."
- Use one clear primary call to action, repeated down the page. Point it to the contact section or a real booking link.
- Show one clear offer with a real price or price range. If the user did not set a price, use the launch price from the fit brief and mark it as a launch price.
- Never invent testimonials, star ratings, client logos, or "100+ happy customers." If the user has no proof yet, use the about section to explain why they are credible and what the first job will look like.
- Set the contact email to the one the user gave. If they chose "placeholder for now" or did not give one, the builder uses `hello@example.com`; keep it, make "replace the contact email" the first item in the README checklist, and tell the user in the final reply. `check_kit.py` reports this as a warning, not a failure. Never invent an email address for the user.
- Keep the visual design consistent with the logo. Do not add a second unrelated palette or a third font.
- Test the page by opening it. For a local preview, run:

  ```bash
  python3 -m http.server 8000 --directory "side-business-kit/<slug>/website"
  ```

  Open `http://127.0.0.1:8000`, check the mobile width, click every nav link and the contact button, and submit the form with a test message.

Do not publish the site, buy a domain, or create a paid hosting account without the user's permission. If they ask you to publish and you have a deployment tool, use it, then verify the live URL before saying it is live. Otherwise, put the exact deploy steps in `README.md`.

## 7. Write the 30-day plan

Read `references/30-day-plan.md` and fill `assets/plan-template.md` into `30-day-plan.md`.

The plan is the heart of the kit. Make it detailed enough that the user can open it each morning and know exactly what to do.

- Pick the closest playbook in the reference: service, digital product, physical product, or content/audience. Blend two playbooks for a hybrid business.
- Include all 30 days, one row per day: focus, action steps, "done when" output, and time.
- Every action must produce something a stranger could check: a list of 25 names, a posted offer, 10 outreach messages sent, a paid order, a testimonial, a price change. "Research the market" or "work on social media" is not a complete action.
- Match the time totals to the user's weekly hours. If they have 3–5 hours a week, use short daily actions and mark catch-up or rest days. Do not hand a 20-hour-a-week plan to someone who has 4 hours. Keep each week at or below the limit, and put each task on a day and time the user can work.
- Check public holidays in the user's area before you place dated tasks. Do not put calls to government offices, insurers, banks or suppliers, or in-person sales, on a weekend or public holiday. Use those days for at-home work or rest.
- Match the spend to the safe budget. Include a small buffer and do not spend on ads before the offer has been sold to real people.
- Put the price and unit economics in the plan. Include a low, base and stretch sales scenario and a realistic 30-day income range. Label estimates as estimates. No income guarantees.
- Include weekly gates: continue, adjust the offer or channel, or stop. Make the rule clear so the user does not keep spending money on an idea with no signal.
- Include the budget table, scoreboard, outreach scripts, risk plan, and a short "next 30 days" section.

## 8. Assemble, check and deliver

1. Write `README.md` with a file map, the fastest way to view the website, how to use the logos, and a short pre-spend checklist (contact email, prices, domain, permits, taxes, insurance). Mention that the kit is a launch plan, not legal, tax or financial advice.
2. Run the kit checker:

   ```bash
   python3 "$SKILL_DIR/scripts/check_kit.py" --out "side-business-kit/<slug>"
   ```

   Fix every failure and re-run. Warnings are fine if you review them and they do not apply.
3. If you cannot write files in the current environment, return the same deliverables inline: the fit brief, all 30 daily plan entries, brand guide, SVG logo code, and the website HTML/CSS. Say clearly that they are files in chat, not saved to disk.

In the final reply, give a short, useful summary:

- The business you picked and the main reason it fits.
- The name, tagline and price.
- The first three actions from the plan.
- Where the files are, and which files to open first.
- What you verified and what the user must still verify (domain, handle, trademark, local permits, prices, email, deployment).

## Quality bar

- **Specific beats generic.** One clear customer, one clear offer, one clear next step. If an idea could be for "anyone", narrow it.
- **Honest numbers beat big numbers.** Use simple unit economics and realistic ranges. A plan that predicts $10,000 in month one from a $0 budget is not helpful.
- **A plan is a sequence of finished things.** Every day should end with an artifact, a sent message, a booked call, a paid order, or a decision.
- **Brand consistency.** The name, tagline, logo, colors, voice and website should feel like one business.
- **Legal and safety.** Flag permits, food safety, licensing, insurance, platform rules and tax records where relevant. Do not recommend work the user is not allowed to do.
- **No fake proof.** No invented testimonials, reviews, user counts, certifications, awards, or scarcity. Real proof only, with permission.

## Files in this skill

- `references/question-bank.md` — the exact 3-round question script and follow-up rules.
- `references/business-ideas.md` — side business idea bank with fit signals, costs and watch-outs.
- `references/selection-rubric.md` — how to score candidates, price the offer and write the fit brief.
- `references/naming-and-brand.md` — naming patterns, availability checks and brand guide fields.
- `references/logo-and-website.md` — logo direction, builder usage, website copy formulas and launch steps.
- `references/30-day-plan.md` — plan rules and daily playbooks for the four business models.
- `assets/fit-brief-template.md` — fill-in structure for the business decision brief.
- `assets/plan-template.md` — fill-in structure for the 30-day plan.
- `assets/website-starter/` — responsive single-page site used by the kit builder.
- `scripts/build_kit.py` — builds logos and scaffolds the website with brand tokens.
- `scripts/check_kit.py` — checks required files, 30 days, weekly time limits, weekday availability, U.S. public holidays, budget totals, links, leftover placeholders, and key facts shared across files.
