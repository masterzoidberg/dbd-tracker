# Killer Guides: architecture and authoring specification

Status: planning deliverable for review. No Killer Guides application code or production guide content has been implemented.

Baseline: the Vercel production source archive supplied on 2026-12-20, extracted to C:/Users/nicol/AppData/Local/Temp/dbd-tracker-vercel-prod-extract-20261221. The production runtime catalog reports game version 10.3.0, 45 killers, and 900 killer add-ons.

## 1. Repository assessment

### Existing architecture

- Ledger is a vanilla JavaScript single-page application. Its views are rendered in src/app.js and bundled by esbuild from scripts/build.mjs into dist/app.js. There is no React, Vue, router, CMS, or server-side page renderer.
- Navigation uses hash routes. src/character-workspace.js validates character IDs and sections such as Overview, Perks, and Power & Add-ons. src/app.js owns the main route dispatch, global navigation state, rendering, and event delegation.
- Killer reference data is generated at build time. data/dbd-killers-live-10.2.1.json is the research/master source; scripts/generate-killer-runtime-catalog.mjs writes data/killer-runtime-catalog.json. Although the filename contains 10.2.1, the embedded gameVersion in both files is 10.3.0 and must be treated as authoritative. The runtime catalog currently has 45 killers and 20 add-ons per killer. Add-on IDs, owning character IDs, names, rarities, and effects are already explicit.
- Killer perks and character identities come from data/catalog.js and the audited perk catalogs. data/asset-manifest.json resolves canonical IDs to validated artwork paths and hashes.
- data/inventory-catalog.js adapts canonical item and add-on data into a shared entity lookup. src/inventory-quantities.js validates saved quantities and ownership. src/survivor-collection.js exposes read-only count helpers. A guide can show owned status and add-on stock without introducing guide-specific player state or modifying inventory.
- Existing visual patterns include the Killer power/add-on workspace and its detail dialog in src/app.js, compact identity headers, inventory rarity badges, responsive cards, and the global styles in styles.css. Guide-specific strategy must remain distinct from authoritative power/perk/add-on descriptions.
- scripts/release.mjs stages a strict runtime allowlist and checks local references. Any generated guide files must join that allowlist and its verification. The production site is a static Vercel output with existing API routes for accounts and persistence; guides need no database or API.
- Tests use node:test and Playwright browser scripts. The production package has no Markdown or frontmatter parser.

### Constraints and conflicts

- The current character workspace is progression-focused and has unsaved-edit safeguards. Guide pages should be separate read-only hash routes so a guide tab cannot accidentally submit inventory or progression edits.
- Vercel ignores docs and test artifacts at deploy time. Put authorable guides under content/killer-guides, not docs, and emit only validated, published guide payloads into dist.
- The production app supports direct-file use for its existing bundled runtime. A lazy per-guide HTTP fetch works on Vercel and with npm start but browsers restrict fetch from file://. Keep the existing tracker functional in file mode; show an actionable local-server message if a guide is opened there. If offline guide browsing from file:// becomes a hard requirement, it needs a separate build-format decision before implementation.
- The roster archive name and the live catalog must be reconciled during authoring. This source has 45 killers; validation must use character IDs in the current catalog rather than assuming an old roster count.

## 2. Recommended feature architecture

### Routes and navigation

Add one main-navigation entry at #killer-guides. Use stable, direct-link routes:

- #killer-guides for the landing page.
- #killer-guide/the-trapper/overview
- #killer-guide/the-trapper/power
- #killer-guide/the-trapper/builds
- #killer-guide/the-trapper/addons
- #killer-guide/the-trapper/mastery/beginner

The route parser must validate the character ID, publication status, primary tab, and optional mastery subsection. Unknown routes produce a clear unavailable state, not an empty page. Tabs and sub-tabs use links and aria-current/aria-selected semantics consistent with the existing app. Browser back/forward restores the selected tab and section.

### Landing page

Build the roster from data/catalog.js, data/killer-runtime-catalog.json, data/asset-manifest.json, and the generated guide index. Reuse existing portrait and power-name lookups. Show guide availability per killer; unpublished guides have a non-link “Coming soon” state. Search killer name and power name. Keep filters small: All / Guide available is enough for the first release. Show owned status from save.characters[id].owned without writing state.

### Shared guide page

Every killer uses one renderer and the same five tabs: Overview, Power, Builds, Add-ons, and Mastery. A compact header resolves portrait, killer name, power name, difficulty/archetype when supplied, owned status, guide revision, and balance version. Use the existing CSS tokens and responsive breakpoints in styles.css.

Use sections that can collapse or be jumped to in long tabs. Keep tab state in the URL. Put a small section index inside long Power, Builds, Add-ons, and Mastery tabs; do not keep a large sticky header on narrow screens.

Reusable UI:

- Entity chip/card: canonical perk or add-on icon, name, rarity where applicable, and a detail link.
- Build summary and expandable build analysis.
- Add-on tier rows S/A/B/C/D/F with rarity visually separate from tier.
- Add-on analysis detail with canonical effect plus guide-authored reasoning.
- Practice drill and troubleshooting row.
- Source / verification badge.

### Source and data flow

1. Author one Markdown file per killer under content/killer-guides/<characterId>.md.
2. A build-time script parses YAML frontmatter and Markdown with a real parser, maps headings and entity links into a small typed guide representation, and validates it against current catalogs.
3. Build emits dist/killer-guides/index.json and one dist/killer-guides/<characterId>.json file per published guide. The index contains only roster display metadata and guide availability. The per-killer payload contains that guide’s authored text and canonical entity IDs.
4. The app fetches the index for the landing page and fetches only the currently opened guide payload. Canonical names, effects, rarities, and icons still resolve from existing game data and asset manifests; the Markdown does not duplicate them.
5. The release allowlist stages generated guide JSON and verifies every payload and referenced local image. Build and release fail for malformed published content or unresolved references.

No database, CMS, account schema, or new service is needed. Use only build-time parsing dependencies if needed: markdown-it for Markdown tokens and YAML for frontmatter. They do not ship in the browser bundle. Keep raw HTML disabled. Restrict external links to HTTPS and local images to the guide media directory. Render validated token structures rather than injecting arbitrary raw HTML.

### Inventory integration

Read owned status and the saved add-on count from the existing save. Show “Owned/Not owned” and “In stock/Not recorded” as optional context. Do not make browsing a guide save data or open a quantity editor. Build examples and guide recommendations are independent of whether a player owns that content.

## 3. Proposed repository layout

~~~text
content/
  killer-guides/
    the-trapper.md
    the-huntress.md
    the-singularity.md
    media/
docs/
  killer-guides-authoring.md
  plans/
    killer-guides-architecture-and-spec.md
src/
  killer-guide-route.js
  killer-guides.js
scripts/
  generate-killer-guides.mjs
dist/
  killer-guides/                 generated; one index plus published guide payloads
tests/
  killer-guide-route.test.js
  killer-guide-content.test.js
  fixtures/killer-guides/
  browser/killer-guides.mjs
~~~

The generated dist payload is a build artifact. A guide is discovered by adding a correctly named published Markdown file; no route table or per-killer component registration is required.

## 4. Authoring specification, version 1

### File and metadata

- One UTF-8 file per killer: content/killer-guides/<characterId>.md.
- The filename and frontmatter characterId must match a current killer in the canonical character catalog.
- Use YAML frontmatter. Required fields: schemaVersion, characterId, status, revision, balanceVersion, lastReviewed, sources.
- status is draft or published. Draft guides do not appear in the site. Published guides must pass all required-section, entity, and coverage checks.
- revision is a positive integer. lastReviewed is ISO date YYYY-MM-DD. balanceVersion is the game baseline checked by the author.
- Each source has a unique readable id, title, HTTPS url, and accessed date. Do not put credentials or private source text in guide files.
- Optional metadata: difficulty, archetype, shortSummary, and author. Do not duplicate the canonical power name or perk/add-on descriptions.

~~~yaml
---
schemaVersion: 1
characterId: the-trapper
status: draft
revision: 1
balanceVersion: "10.3.0"
lastReviewed: "2026-12-19"
difficulty: beginner
archetype: territorial setup
shortSummary: Prepare useful routes and convert Survivor movement into trap pressure.
sources:
  - id: official-wiki-trapper
    title: The Trapper — Dead by Daylight Wiki
    url: https://deadbydaylight.wiki.gg/wiki/Evan_MacMillan
    accessed: "2026-12-19"
---
~~~

### Top-level headings

Use exactly these H1 headings in this order:

1. Overview
2. Power
3. Builds
4. Add-ons
5. Mastery
6. Sources and Verification

The first five are the user-facing tabs. Sources and Verification is a compact final reference section, not a sixth tab.

### Supported Markdown

Support paragraphs, H2-H5 headings at the documented levels, ordered and unordered lists, tables, bold, italic, inline code for literal controls, HTTPS links, local images with descriptive alt text, and blockquotes. Disable raw HTML. Reject unknown top-level sections and unsupported link schemes instead of silently dropping content.

Entity references use ordinary Markdown links with a Ledger scheme. The visible label is an author aid; the renderer uses canonical data for the displayed entity name and icon:

- Perk: [Brutal Strength](ledger:perk/brutal-strength)
- Add-on: [Fastening Tools](ledger:addon/trapper/fastening-tools)
- Power: [Bear Trap](ledger:power/the-trapper)
- Source: [Official Wiki](ledger:source/official-wiki-trapper)

Perk targets are existing canonical perk slugs. Add-on targets use the readable research identity killerSlug/addonSlug and resolve through the current master data to an existing runtime add-on ID. Validate owner against frontmatter. A display-name-only reference is invalid. Cross-section links use normal hash links generated from stable IDs, such as [Flexible Territory](#build-flexible-territory).

Use this blockquote form when a particular mechanic needs a visible qualification:

~~~markdown
> **Verification: unverified.** Confirm this interaction in the current game before presenting it as established.
~~~

Allowed verification labels: current, historical, strategic, unverified, experimental, conflict. A patch version alone does not prove that strategy or a mechanical claim was rechecked.

### Section contracts

#### Overview

Required subsections: Identity, Strengths, Weaknesses, Core Gameplay Loop, Quick Start, Starting Loadout, Learning Priorities. The Starting Loadout links to one build ID already declared under Builds. Do not copy the full build analysis.

#### Power

Required: a plain-language introduction and at least one repeatable Ability subsection. Each Ability has a stable lowercase ID and a human-readable title. Add optional subsections for controls, mechanics, resources, attack/perk interactions, decision rules, counterplay, edge cases, and examples. Mechanics may use a table with Name, Value, Unit, Conditions, Notes. Do not force fields that do not apply to that killer.

#### Builds

Include one or more Build subsections. Each build has a unique stable ID, short description, experience level, and strategy tags. Its Equipment table must contain four perk references and two add-on references, except a build explicitly tagged adept may contain exactly that killer’s three unique perks. Add-ons remain two unless an authored challenge says otherwise.

Required build analysis: Summary; Perk Analysis with one entry per equipped perk; Add-on Analysis with one entry per equipped add-on; How to Play; Limitations and Counterplay. Alternatives and substitution tradeoffs are encouraged where meaningful. Build references must resolve to canonical entities. Do not copy canonical effect text.

#### Add-ons

Required: one Tier List table with every current add-on for the killer exactly once, a tier S/A/B/C/D/F, and zero or more descriptive tags. Current inventory happens to contain 20 add-ons per killer, but validation derives expected coverage from the catalog and does not hardcode 20.

Every add-on also needs an individual analysis entry. Include its practical reason for ranking, strengths, limitations, useful conditions, and relevant combinations. The canonical effect and rarity are resolved from the catalog, not copied into the Markdown. Recommended pairings are optional; each pairing must reference two distinct add-ons owned by this killer.

#### Mastery

Required sections: Beginner, Intermediate, Advanced, Troubleshooting. The first three can contain repeatable Tile, Practice Drill, and Match Scenario subsections. Troubleshooting must contain at least one symptom/cause/action entry for a published guide. Killer-specific geometry and mechanics belong in guide content, not frontend branches.

#### Sources and Verification

List the source IDs declared in frontmatter and summarize the coverage they support. Claims with unresolved evidence use a Verification blockquote near the claim. Do not mark a guide current solely because canonical perk/add-on text updates automatically.

### Validation levels

Errors that block publication: invalid or duplicate killer guide; malformed YAML; missing required heading; invalid tab order; duplicate section/build ID; malformed build; unresolved or wrong-owner entity; invalid tier/tag; missing/duplicate add-on from the tier list; missing add-on analysis; invalid cross-reference; non-HTTPS source; unsafe image path; raw HTML or unsupported markup.

Warnings: guide balanceVersion differs from current catalog; guide has old lastReviewed date; optional advice lacks a source note; missing optional diagrams; or an unusual mechanic is marked unverified/experimental/conflict. A version mismatch marks the landing/header “Review needed” and explains which version was reviewed; it does not silently label the content current or block all unrelated site builds.

Commands proposed for implementation: npm run guides:validate for all content with file/heading-level diagnostics; npm run guides:validate -- --strict for CI; npm run build validates published guides and generates payloads. Drafts may omit publication-only sections but still must parse and may not contain invalid entity references.

## 5. Blank reusable template

Copy this file and replace placeholders. Remove optional blocks that do not apply. Do not publish until the Tier List and individual add-on analysis cover the current killer catalog.

~~~markdown
---
schemaVersion: 1
characterId: <canonical-character-id>
status: draft
revision: 1
balanceVersion: "<current-game-version>"
lastReviewed: "YYYY-MM-DD"
difficulty: <optional>
archetype: <short playstyle phrase>
shortSummary: <one-sentence player-facing summary>
sources:
  - id: <source-id>
    title: <source title>
    url: https://<source-url>
    accessed: "YYYY-MM-DD"
---

# Overview

## Identity
<What the killer does, their pressure source, and what players should prioritize.>

## Strengths
- <Killer-specific strength and its practical consequence.>

## Weaknesses
- <Killer-specific limitation and when it matters.>

## Core Gameplay Loop
1. <Action and decision.>
2. <Action and decision.>

## Quick Start
<Opening priorities, first chase, basic power use, resource rule, and beginner mistakes.>

## Starting Loadout
[<Build name>](#build-<build-id>) — <one concise reason this is a useful starting point.>

## Learning Priorities
1. <Skill to learn first.>
2. <Skill to learn next.>

# Power

## Introduction
<Plain-language explanation before detailed mechanics.>

## Ability: <ability-id> — <Ability Name>
<Activation, controls, requirements, cancellation, recovery, and practical use.>

### Mechanical Reference
| Name | Value | Unit | Conditions | Notes |
| --- | --- | --- | --- | --- |
| <measurement> | <value> | <unit> | <condition> | <qualification> |

## Resource Management
<Optional. Charges, ammunition, forms, traps, cooldowns, or other resources.>

## Attack and Perk Interactions
<Optional. Basic versus special attacks and relevant exceptions.>

## Survivor Counterplay
<What Survivors can do and how the killer should respond.>

## Practical Examples
<Optional scenarios or diagrams with alt text.>

# Builds

## Build: <build-id> — <Build Name>
<One-sentence identity. Tags: general-purpose, beginner-friendly.>

### Equipment
| Slot | Canonical entity |
| --- | --- |
| Perk | [<perk name>](ledger:perk/<perk-id>) |
| Perk | [<perk name>](ledger:perk/<perk-id>) |
| Perk | [<perk name>](ledger:perk/<perk-id>) |
| Perk | [<perk name>](ledger:perk/<perk-id>) |
| Add-on | [<add-on name>](ledger:addon/<killer-slug>/<addon-slug>) |
| Add-on | [<add-on name>](ledger:addon/<killer-slug>/<addon-slug>) |

### Summary
<Objective, playstyle, and why it fits this killer.>

### Perk Analysis
#### [<perk name>](ledger:perk/<perk-id>)
<Role in this build, killer-specific synergy, trigger/limits, and alternative.>

### Add-on Analysis
#### [<add-on name>](ledger:addon/<killer-slug>/<addon-slug>)
<Why selected, combination, limits, and substitute tradeoff.>

### How to Play
#### Opening
<Actionable instructions.>
#### Chase
<Actionable instructions.>
#### Midgame and Endgame
<Actionable instructions.>

### Limitations and Counterplay
<Map, activation, Survivor counterplay, or resource limits.>

## Build: <adept-build-id> — Adept
<Tags: adept. Use exactly three unique perks and do not invent a fourth.>

### Equipment
| Slot | Canonical entity |
| --- | --- |
| Perk | [<unique perk>](ledger:perk/<perk-id>) |
| Perk | [<unique perk>](ledger:perk/<perk-id>) |
| Perk | [<unique perk>](ledger:perk/<perk-id>) |
| Add-on | [<add-on name>](ledger:addon/<killer-slug>/<addon-slug>) |
| Add-on | [<add-on name>](ledger:addon/<killer-slug>/<addon-slug>) |

<Use the same analysis subsections where useful. Remove this entire optional build if it is not useful.>

# Add-ons

## Tier List
| Add-on | Tier | Tags |
| --- | --- | --- |
| [<add-on>](ledger:addon/<killer-slug>/<addon-slug>) | B | beginner-friendly |

## Individual Add-on Analysis
### [<add-on>](ledger:addon/<killer-slug>/<addon-slug>)
**Why this tier:** <Practical value in ordinary matches.>
**Strengths:** <Specific payoff.>
**Limitations:** <Tradeoff or counterplay.>
**Best use:** <Conditions and recommendations.>

## Recommended Combinations
### [<add-on A>](ledger:addon/<killer-slug>/<addon-a>) + [<add-on B>](ledger:addon/<killer-slug>/<addon-b>)
<Combined purpose, interaction, suitable playstyle, and limitations.>

# Mastery

## Beginner
### First-match priorities
<Content.>
### Practice Drill: <drill-id>
**Goal:** <Skill.> **Steps:** <Repeatable exercise.> **Success:** <Observable result.>

## Intermediate
### Tile: <tile-id> — <Tile Name>
<Approach, routes, power interaction, positioning, mindgames, mistakes, and abandon/commit rule.>
### Practice Drill: <drill-id>
**Goal:** <Skill.> **Steps:** <Exercise.> **Success:** <Observable result.>

## Advanced
<Specialist mechanics, coordinated counterplay, and advanced practice.>

## Troubleshooting
| Symptom | Likely cause | Response | Related section |
| --- | --- | --- | --- |
| <observable problem> | <cause> | <specific change> | <section link> |

# Sources and Verification

| Source ID | Claims or sections supported | Notes |
| --- | --- | --- |
| <source-id> | <sections> | <limits or conflicts> |
~~~

## 6. Representative Trapper example

This is a structure demonstration, not an audited production guide. It is deliberately marked draft and contains only a sample of the Trapper’s 20 add-ons, so it must fail publication coverage checks until completed and fact-checked.

~~~markdown
---
schemaVersion: 1
characterId: the-trapper
status: draft
revision: 1
balanceVersion: "10.3.0"
lastReviewed: "2026-12-19"
difficulty: beginner
archetype: territorial setup
shortSummary: Establish useful traps, then pressure Survivors toward prepared routes.
sources:
  - id: official-wiki-trapper
    title: The Trapper — Dead by Daylight Wiki
    url: https://deadbydaylight.wiki.gg/wiki/Evan_MacMillan
    accessed: "2026-12-19"
---

# Overview

## Identity
The Trapper is a territorial basic-attack Killer. His Bear Traps turn Survivor routes into resources: a good setup narrows choices and can convert a chase into a catch.

## Strengths
- Can make a route dangerous before a chase reaches it.
- A caught Survivor can be converted into pressure if the Trapper is close enough to respond.

## Weaknesses
- Setup costs time and can be weakened when Survivors disarm traps.
- Traps placed far from likely traffic may contribute nothing during the match.

## Core Gameplay Loop
1. Choose a compact territory near useful routes and objectives.
2. Place a small connected set of traps at likely path choices.
3. Start chases that herd Survivors toward prepared routes.
4. Convert catches or denied paths into downs, then return to useful territory.
5. Reposition traps when the match moves away from the setup.

## Quick Start
Spend the opening placing a few traps on routes you can reach again. Do not empty the map of setup time before applying pressure. In chase, use the trap to make one route unattractive and keep a conventional attack route available. Avoid putting every trap in obvious open ground.

## Starting Loadout
[Flexible Territory](#build-flexible-territory) supports an early setup while keeping chase and slowdown value.

## Learning Priorities
1. Recognize the routes Survivors actually use.
2. Learn to herd toward an armed trap without giving up too much distance.
3. Track carried traps and relocate disarmed traps when needed.

# Power

## Introduction
Bear Traps immobilize Survivors who step into an armed trap. The Trapper can place carried traps or reset disarmed traps. The value comes from choosing useful locations and making chase paths predictable.

## Ability: bear-trap — Bear Trap
The Trapper collects disarmed traps, carries a limited supply, and arms them at chosen locations. Set and reset actions have an animation commitment. A caught Survivor may escape, be rescued, or be picked up by the Trapper. Use terrain and Survivor pathing to conceal a trap without blocking your own return route.

### Mechanical Reference
| Name | Value | Unit | Conditions | Notes |
| --- | --- | --- | --- | --- |
| Base movement speed | 4.6 | m/s | Standard movement | Catalog reference; recheck against the current power data. |
| Carried trap capacity | 2 | traps | Base power | Additional conditions belong in the full audited guide. |
| Setting time | 2.5 | seconds | Base setting action | Includes the full animation. |

## Resource Management
Count traps in your inventory and consider the time needed to collect or reposition them. Do not keep resetting a trap in a location Survivors have already learned to avoid.

## Attack and Perk Interactions
The base power permits a direct pick-up from a caught trap. Perk interactions must be checked against current perk conditions before publication.

## Survivor Counterplay
Survivors can watch common routes and disarm visible traps. Move a trap or change the chase angle when the same location has become predictable.

## Practical Examples
At a loop with two exits, prepare the exit that connects to your patrol route, then approach so the Survivor has a reason to choose it. This is a setup example, not a guaranteed catch.

# Builds

## Build: flexible-territory — Flexible Territory
Tags: general-purpose, beginner-friendly.

### Equipment
| Slot | Canonical entity |
| --- | --- |
| Perk | [Corrupt Intervention](ledger:perk/corrupt-intervention) |
| Perk | [Brutal Strength](ledger:perk/brutal-strength) |
| Perk | [Surge](ledger:perk/surge) |
| Perk | [Scourge Hook: Pain Resonance](ledger:perk/scourge-hook-pain-resonance) |
| Add-on | [Fastening Tools](ledger:addon/trapper/fastening-tools) |
| Add-on | [Trapper Sack](ledger:addon/trapper/trapper-sack) |

### Summary
Slow the opening enough to place a compact network, then use straightforward chase tools while rotating between useful territory. The equipment links resolve to Ledger’s canonical descriptions.

### Perk Analysis
#### [Corrupt Intervention](ledger:perk/corrupt-intervention)
Use its opening pressure window to establish a limited setup. Leave the territory when the opening condition ends or when the match position calls for it.

#### [Brutal Strength](ledger:perk/brutal-strength)
Provides a simple chase option when a prepared route is unavailable. It does not replace trap placement decisions.

#### [Surge](ledger:perk/surge)
Use the down to create generator pressure where its current trigger conditions apply. Verify those conditions against the canonical perk data.

#### [Scourge Hook: Pain Resonance](ledger:perk/scourge-hook-pain-resonance)
Adds a hook-based pressure plan. Its value depends on hook access and current perk rules.

### Add-on Analysis
#### [Fastening Tools](ledger:addon/trapper/fastening-tools)
Illustrative rationale: pair the faster setup plan with an extra trap supply. Verify the precise effect and current combination before publishing.

#### [Trapper Sack](ledger:addon/trapper/trapper-sack)
Illustrative rationale: consider it when the plan benefits more from carrying supply than from a narrower specialist effect. Confirm the current catalog effect.

### How to Play
#### Opening
Choose a small territory and place only the traps that support it. Avoid extending setup into remote corners.
#### Chase
Approach from an angle that makes a prepared route attractive. If the Survivor reads it, continue the chase normally.
#### Midgame and Endgame
Rotate toward objectives and hooks that remain connected to the trap network. Do not keep defending an empty setup after the match moves.

### Limitations and Counterplay
Survivors who disarm or avoid the prepared routes reduce the value of setup perks and add-ons. Shift the territory and use the build’s ordinary chase tools.

## Build: adept-trapper — Adept Trapper
Tags: adept, challenge.

### Equipment
| Slot | Canonical entity |
| --- | --- |
| Perk | [Agitation](ledger:perk/agitation) |
| Perk | [Brutal Strength](ledger:perk/brutal-strength) |
| Perk | [Unnerving Presence](ledger:perk/unnerving-presence) |
| Add-on | [Bear Oil](ledger:addon/trapper/bear-oil) |
| Add-on | [Makeshift Wrap](ledger:addon/trapper/makeshift-wrap) |

### Summary
Illustrative adept layout with exactly the three unique perks; it does not invent a fourth perk.

### How to Play
Keep setup compact and use the three-perk loadout as a challenge. Add-on choice is illustrative and requires current mechanical review.

# Add-ons

## Tier List
This sample intentionally does not cover the complete roster and cannot be published.

| Add-on | Tier | Tags |
| --- | --- | --- |
| [Bear Oil](ledger:addon/trapper/bear-oil) | C | setup |
| [Makeshift Wrap](ledger:addon/trapper/makeshift-wrap) | B | specialist |
| [Fastening Tools](ledger:addon/trapper/fastening-tools) | A | resource-management |
| [Trapper Sack](ledger:addon/trapper/trapper-sack) | A | beginner-friendly |

## Individual Add-on Analysis
### [Bear Oil](ledger:addon/trapper/bear-oil)
**Why this tier:** Illustrative sample only; confirm current value before assigning a final rating.
**Strengths:** A situational setup benefit.
**Limitations:** Does not itself guarantee that a Survivor uses the trap.
**Best use:** Evaluate in a plan that hides or protects a trap.

### [Makeshift Wrap](ledger:addon/trapper/makeshift-wrap)
**Why this tier:** Illustrative specialist rating; verify against the current catalog.
**Strengths:** May change how the Trapper interacts with a trap.
**Limitations:** Its value depends on the current effect and the player’s trap paths.
**Best use:** Consider only after the exact effect is checked.

### [Fastening Tools](ledger:addon/trapper/fastening-tools)
**Why this tier:** Illustrative sample, not an audited rank.
**Strengths:** Potential setup consistency.
**Limitations:** Setup time still competes with chase pressure.
**Best use:** Pair with a compact territory.

### [Trapper Sack](ledger:addon/trapper/trapper-sack)
**Why this tier:** Illustrative sample, not an audited rank.
**Strengths:** Potential supply flexibility.
**Limitations:** Carrying supply does not make remote traps useful.
**Best use:** Use only when the extra supply supports a reachable network.

## Recommended Combinations
### [Fastening Tools](ledger:addon/trapper/fastening-tools) + [Trapper Sack](ledger:addon/trapper/trapper-sack)
Illustrative pairing: one slot supports setup speed and the other supply. Confirm both current effects and their interaction before publishing this recommendation.

# Mastery

## Beginner
### Practice Drill: three-route-network
**Goal:** Place traps where likely paths meet. **Steps:** Choose a compact territory, place three traps on different route choices, and record which routes Survivors take. **Success:** Each placement protects a plausible route and remains reachable.

## Intermediate
### Tile: killer-shack — Killer Shack
Identify likely approaches and exits before setting a trap. Keep a route open for your own chase and avoid assuming every Survivor will take the same window or pallet path.

### Practice Drill: controlled-herding
**Goal:** Make a Survivor choose between two routes. **Steps:** Approach from one side of a loop and observe whether your positioning changes their route. **Success:** You preserve chase pressure without forcing a predictable, easily avoided trap.

## Advanced
Use route prediction and match state to decide whether a trap should defend territory, interrupt a rotation, or be moved. Advanced trap techniques need separate current-game verification before inclusion.

## Troubleshooting
| Symptom | Likely cause | Response | Related section |
| --- | --- | --- | --- |
| Traps are repeatedly disarmed | Placements are visible or predictable | Move one trap and change the approach angle | [Power](#power) |
| Setup produces no pressure | Traps are too remote from chases and objectives | Shorten the network and rotate sooner | [Core Gameplay Loop](#core-gameplay-loop) |

# Sources and Verification

| Source ID | Claims or sections supported | Notes |
| --- | --- | --- |
| official-wiki-trapper | Current power and add-on catalog references | This example still needs claim-by-claim review and current in-game verification. |

> **Verification: unverified.** All strategic rankings, build rationales, and numerical examples above are illustrative placeholders, not recommendations for live publication.
~~~

## 7. Implementation roadmap

### Phase 0 — Content contract and scope

Tasks: review this specification; confirm public-match tier perspective; decide whether direct-file Killer Guides support is required; reconcile any roster aliases in the research archive with current character IDs.

Acceptance: one approved file contract, stable entity reference grammar, and explicit publication rules. No frontend feature work in this phase.

### Phase 1 — Parser and deterministic validation

Changes: add content/killer-guides, docs/killer-guides-authoring.md, a build-time parser/validator, a validation CLI, fixtures, and the minimal build-time Markdown/YAML dependencies. Validate headings, frontmatter, IDs, perk ownership, add-on ownership, tier entries, coverage, links, sources, media, and build loadouts.

Acceptance: valid draft parses; incomplete draft remains unpublished; invalid published fixture fails with file, section, and entity diagnostics; adding a new killer file requires no code registration.

### Phase 2 — Generated output and release integration

Changes: generate a small guide index and one JSON payload per published killer under dist/killer-guides; include the payloads in scripts/release.mjs runtime staging and path checks.

Acceptance: build output is deterministic; only the opened killer guide is loaded; generated references and images are staged; the release checker verifies guide dependencies without weakening unrelated checks.

### Phase 3 — Landing, routes, and shared reader

Changes: one nav entry; tested route parser; landing roster/search/availability/ownership; shared header and tab reader; responsive section navigation; clear empty, draft, stale, and missing states.

Acceptance: a published guide opens from the landing page and from a pasted URL; unpublished guides never open an empty page; back/forward, keyboard, narrow screen, and non-guide routes continue to work.

### Phase 4 — Trapper pilot

Changes: author and review one complete Trapper file; render all five tabs; complete ratings and analysis for every current Trapper add-on; verify every build, entity, source, and claim.

Acceptance: Trapper passes strict validation and demonstrates repeated abilities, build variants, full add-on coverage, drills, troubleshooting, and source notes. The illustrative sample above is not production content.

### Phase 5 — Incremental roster authoring

Add and validate guides one file at a time. Stress-test the model with Huntress (projectile/charge/ammo mechanics) and Singularity (multi-part power, mode/resource/counterplay relationships) before treating the schema as stable.

Acceptance: these contrasting guides fit the same route and renderer without killer-specific frontend branches. Expand the roster only after research passes editorial and mechanical checks.

### Initial release

Include the reader infrastructure, landing page, validation, release integration, and a fully reviewed Trapper guide. Publish other guides incrementally after content review.

Defer: community submissions, guide voting, user comments, remote CMS, database storage, automated build generation from the research archive, personalized build recommendations, and custom diagrams for every killer.

## 8. Testing and acceptance plan

### Unit and build validation

- Route parsing: valid killer/tab/sub-tab; malformed path; unknown killer; unpublished guide; stable copied links; back/forward state.
- Metadata: malformed YAML, invalid schema version, filename/character mismatch, duplicate guide, invalid source date/URL, and draft versus published requirements.
- Canonical resolution: valid and invalid perk IDs; wrong role; readable add-on research ID maps to exactly one current runtime ID; wrong killer owner; missing asset manifest entry.
- Content structure: required headings, duplicate IDs, unsupported headings/HTML/schemes, safe image paths, external HTTPS links, and internal references.
- Builds: four perks/two add-ons; adept exactly three unique perks; duplicate slots; missing analysis; invalid entity; alternative references.
- Add-ons: all current owner add-ons occur exactly once in the tier table; each receives analysis; valid tiers/tags; pairings resolve to two distinct add-ons from the same killer.
- Incremental publication: adding one valid published file changes only the guide index and that guide payload; drafts are omitted.
- Patch drift: when catalog gameVersion changes, old guide metadata yields a visible review-needed state and a validation warning.
- Generation: deterministic JSON, no lost authored blocks, no unsafe rendered HTML, and release staging rejects missing or escaping files.

### Browser acceptance

- Landing search by killer and power; available/coming-soon states; owned indicator; keyboard navigation.
- All five tabs and Mastery subsections are deep-linkable, announce their state to assistive technology, and preserve browser history.
- Build cards open and close analysis without losing the selected route; perk/add-on links show canonical data plus guide strategy.
- Add-on tier ranking stays distinct from rarity; selection works by keyboard and touch; inventory count is read-only.
- Desktop, tablet, and mobile layouts have no horizontal page overflow; long details remain navigable; text and focus contrast meet the Ledger design.
- Power complexity fixture for Huntress and Singularity verifies variable abilities, stats, resources, and optional sections without custom view code.
- Non-guide tracker flows and API/account behavior remain intact; guide browsing never changes save data.

### Release commands and rollout gate

Planned checks: npm run guides:validate -- --strict; npm test; npm run build; npm run test:browser; npm run release (including its staged-runtime smoke checks). Test the built static output before any deployment. Do not deploy a new production version as part of planning.

## 9. Decisions and risks

Recommended decisions: keep content in Markdown; use frontmatter only for file-level metadata; use ordinary Markdown links with a Ledger URL scheme for canonical entity references; compile at build time; retain guide prose separately from canonical game facts; derive coverage from the live catalog.

Approval checkpoint: review this specification and the Trapper shape before Phase 1. The only open architecture decision is whether guides themselves must work when opening index.html directly from file://; the smallest initial design assumes Vercel or npm start for guide payload loading.

Primary risks: stale mechanics after a patch; incomplete addon coverage; ambiguity in research archive IDs; bloated or unsafe content parsing; weakening release staging; and introducing a second, writable path into player save state. The proposed validator, typed generated payload, source notes, and read-only inventory integration address these risks.
