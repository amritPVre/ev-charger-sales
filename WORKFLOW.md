# EV charger sales plugin: workflow and capabilities

**Version 0.3.0** · 9 skills · 10 region price books · 84 charger models from 10 manufacturers

This plugin gives an EV charger sales and installation team a complete sales workflow inside Claude chat, for any company in any country:

- find leads and tenders;
- track the pipeline;
- research accounts and draft outreach;
- build decks and technical offers;
- cost the job;
- show the client the payback.

Every skill ends in a **dashboard with next-step buttons**, so one result leads straight to the next action.

**Contents**

1. [The plugin at a glance](#1-the-plugin-at-a-glance)
2. [A typical sales journey](#2-a-typical-sales-journey)
3. [Skills: functions, inputs and outputs](#3-skills-functions-inputs-and-outputs)
4. [Inside each workflow](#4-inside-each-workflow)
5. [Inputs checklist](#5-inputs-checklist)
6. [Deliverables](#6-deliverables)
7. [Price books and manufacturers](#7-price-books-and-manufacturers)
8. [What the plugin remembers](#8-what-the-plugin-remembers)
9. [Optional connectors](#9-optional-connectors)
10. [Guardrails](#10-guardrails)

---

## 1. The plugin at a glance

```mermaid
flowchart LR
    subgraph IN["WHAT YOU GIVE IT"]
        direction TB
        I1["Company profile<br/>home country, cities,<br/>currency, margin"]
        I2["Target location<br/>and mode"]
        I3["Team tracker<br/>Excel or SharePoint"]
        I4["Tender notice<br/>or reference"]
        I5["Project scope<br/>chargers, cables,<br/>trench, approvals"]
        I6["Optional extras<br/>PPT template, datasheets,<br/>own price book"]
    end

    subgraph PLUGIN["EV CHARGER SALES PLUGIN"]
        direction TB
        SETUP["ev-sales-setup"]
        subgraph FIND["Find"]
            LF["ev-lead-finder"]
            TR["ev-tender-radar"]
        end
        subgraph TRACK["Track"]
            PD["ev-pipeline-dashboard"]
        end
        subgraph WIN["Win"]
            AB["ev-account-brief"]
            OB["ev-offer-builder"]
            CF["ev-client-financials"]
        end
        subgraph PRICE["Price"]
            CO["ev-costing"]
            PC["ev-product-catalog"]
        end
        DS[("Data store<br/>profile, lead log,<br/>products, prices")]
        PB[["10 region<br/>price books"]]
    end

    subgraph OUT["WHAT YOU GET"]
        direction TB
        O1["Dashboards with<br/>next-step buttons"]
        O2["Lead and tender<br/>lists .xlsx"]
        O3["Outreach drafts<br/>email and LinkedIn"]
        O4["Intro deck and<br/>technical offer .pptx"]
        O5["Costed BOQ .xlsx"]
        O6["Client financial<br/>slides"]
    end

    I1 --> SETUP
    I2 --> LF
    I4 --> TR
    I3 --> PD
    I5 --> CO
    I6 --> OB
    SETUP --> DS
    LF --> AB --> OB
    TR --> CO
    CO --> OB
    CO --> CF --> OB
    PC --> OB
    PB --> CO
    DS -.-> LF
    DS -.-> CO
    FIND --> O2
    PLUGIN --> O1
    AB --> O3
    OB --> O4
    CO --> O5
    CF --> O6

    classDef input fill:#F1F5F9,stroke:#64748B,color:#0F172A
    classDef skill fill:#DBEAFE,stroke:#1D4ED8,color:#0F172A
    classDef store fill:#FEF3C7,stroke:#B45309,color:#0F172A
    classDef output fill:#DCFCE7,stroke:#15803D,color:#0F172A
    class I1,I2,I3,I4,I5,I6 input
    class SETUP,LF,TR,PD,AB,OB,CF,CO,PC skill
    class DS,PB store
    class O1,O2,O3,O4,O5,O6 output
```

| Stage | Skills | Capability |
|---|---|---|
| **Set up** | `ev-sales-setup` | Company profile, home cities, currency, margins, region price book, optional connectors and template, private data store |
| **Find** | `ev-lead-finder`, `ev-tender-radar` | Scored commercial and domestic leads with dated public sources and no repeats; open tenders by deadline and fit; go/no-go checks |
| **Track** | `ev-pipeline-dashboard` | Pipeline value, weighted value, win rate, overdue and stale deals from the team tracker |
| **Win** | `ev-account-brief`, `ev-offer-builder`, `ev-client-financials` | Account research and outreach; intro decks and technical offers in PowerPoint; payback and sensitivity slides |
| **Price** | `ev-costing`, `ev-product-catalog` | Costed BOQ from 10 region price books with duty by country of origin; 84 charger models with specs and recommendations |

---

## 2. A typical sales journey

Each arrow is a button on the dashboard of the step before it. Any step can also be started on its own by asking Claude.

```mermaid
flowchart LR
    A["Set up<br/>once"] --> B["Lead finder"]
    A --> C["Tender radar"]
    B -->|Brief| D["Account brief"]
    B -->|Add to tracker| P["Pipeline dashboard"]
    D -->|Intro deck| E["Intro deck .pptx"]
    D -->|Add to tracker| P
    C -->|Go / no-go| F["Go / no-go check"]
    F -->|Costing| G["Costing BOQ"]
    F -->|Tech offer| H["Technical offer .pptx"]
    G -->|Tech offer| H
    G -->|Financial slides| I["Client financials"]
    I --> H
    E --> P
    H --> P
    P -->|Draft follow-up<br/>Log update| P

    classDef skill fill:#DBEAFE,stroke:#1D4ED8,color:#0F172A
    classDef doc fill:#DCFCE7,stroke:#15803D,color:#0F172A
    class A,B,C,D,F,G,I,P skill
    class E,H doc
```

---

## 3. Skills: functions, inputs and outputs

| Skill | Ask Claude… | Inputs (required · optional) | What you get |
|---|---|---|---|
| **ev-sales-setup** | "Set up the EV sales plugin" | **Required:** company name and website; home country and cities; currency; default and minimum margin; lead modes. **Optional:** lead-data connectors, PowerPoint template, filled price book, profile details (legal name, contacts, registrations, signature, warranty, references) | Private data store; region price book picked from your location; setup dashboard showing what's done and missing |
| **ev-lead-finder** | "Run the EV lead finder for Dubai Marina, commercial" | **Required:** location (or home cities from setup). **Optional:** mode (commercial, domestic, both), look-back months, list size (15, max 25) | 15–25 scored leads, each with a dated public source, broken down by local area, repeats skipped; Excel export; lead log updated |
| **ev-tender-radar** | "Run the EV tender radar for Saudi Arabia" · "Go/no-go for tender 123/2026" | **Required:** country (or home country). **Optional:** city, issuer, time window, attached notices, team tracker | Open tenders ranked by closing date and fit score; go/no-go checklist (Pass / Risk / Fail) and recommendation; Excel export; optional weekly scheduled run |
| **ev-pipeline-dashboard** | "Show the EV pipeline dashboard" | **Required:** the team tracker (attached, or via a Microsoft 365 / Google Drive connector). **Optional:** none; a blank template and sample data are included | Pipeline, weighted value, win rate, overdue actions, stage breakdown, leads needing action; follow-up drafts; weekly summary; updated tracker row as a file |
| **ev-account-brief** | "Run the EV account brief for <company>" | **Required:** company name (and site, if known). **Optional:** signal from the lead finder, language for outreach | Why-now signals with dated sources; fit score; buying route and roles; charger need estimate with catalog models; email (80–120 words) and LinkedIn note; lead log updated |
| **ev-offer-builder** | "Build the EV intro deck for <company>" · "Build the EV technical offer for tender <ref>" | **Required:** client name and context. **Optional:** company PPT template, tender scope, costing or cable sizing from this chat, drawings, financial slides | Ready-to-edit PowerPoint: intro deck or full technical offer with catalog specs and images; placeholders clearly marked |
| **ev-costing** | "Run the EV costing for this project" · "Compare with ABB and a local brand" · "Send me our price book" | **Required:** project scope (charger models and quantities, cable runs, trench length and surface, sites, approvals). **Optional:** per-project prices, rate changes, country or state, own filled price book | Excel BOQ with live formulas: cost to company, duty by origin, overheads, bonds, sell price, margin options (8–20%), local currency with VAT / GST / sales tax; costing dashboard |
| **ev-client-financials** | "Make the EV client financial slides" | **Required:** a commercial client; answers to one short form (usage, tariffs, selling price, project life). **Prefilled:** investment from the costing, charger mix, currency, O&M | Payback, NPV and sensitivity; 3 slides (investment summary, cumulative cash chart, sensitivity table) added to the offer or stand-alone |
| **ev-product-catalog** | "Recommend a charger for a fleet depot" · "Add this datasheet" · "Send me the manufacturer catalogue" | **Required:** the use case, or a datasheet to add. **Optional:** power range, connector, maker, country of origin | 1–3 recommended models with trade-offs and cited specs; spec rows and images for offers; new products saved for every skill; manufacturer catalogue workbook |

---

## 4. Inside each workflow

### 4.1 Setup and the data store

```mermaid
flowchart TD
    A["Set up the EV sales plugin"] --> B{"Data store<br/>exists?"}
    B -->|Yes| H["Setup dashboard<br/>done and missing items"]
    B -->|No| C["One round of questions<br/>company, home country and cities,<br/>currency, margins, lead modes"]
    C --> D["Pick the region price book<br/>from the home location<br/>e.g. USA book, Texas"]
    D --> E{"Artifact database<br/>available?"}
    E -->|Yes| F[("Private data page<br/>Company EV sales data")]
    E -->|No| G[("EV Sales Data.xlsx<br/>attached to each run")]
    F --> X["Optional extras<br/>lead connectors, PPT template,<br/>price book copy, profile details"]
    G --> X
    X --> H

    classDef q fill:#FEF3C7,stroke:#B45309,color:#0F172A
    classDef s fill:#DBEAFE,stroke:#1D4ED8,color:#0F172A
    class B,E q
    class A,C,D,X,H s
```

### 4.2 Lead finder

```mermaid
flowchart TD
    A["Scope<br/>location, mode, look-back:<br/>6 months first run, then 3"] --> B["Load the lead log"]
    B --> C["Research dated public signals<br/>EV news and segment searches"]
    C --> D{"Signal inside the<br/>look-back window?"}
    D -->|No| D1["Dropped, counted"]
    D -->|Yes| E{"Already in<br/>the lead log?"}
    E -->|Repeat| E1["Skipped, counted"]
    E -->|Returning with<br/>a new signal| F["Keep, labelled Returning"]
    E -->|New| F2["Keep"]
    F --> G["Validate with a connector<br/>if connected"]
    F2 --> G
    G --> H["Score and tier<br/>trigger 30, fit 25, location 15,<br/>timing 15, access 15"]
    H --> I["Dashboard<br/>leads by local area,<br/>Brief, Intro deck, Add to tracker"]
    I --> J[("Lead log updated<br/>new, returning, run record")]
    I --> K["Export leads .xlsx"]

    classDef q fill:#FEF3C7,stroke:#B45309,color:#0F172A
    classDef s fill:#DBEAFE,stroke:#1D4ED8,color:#0F172A
    classDef o fill:#DCFCE7,stroke:#15803D,color:#0F172A
    classDef m fill:#F1F5F9,stroke:#94A3B8,color:#475569
    class D,E q
    class A,B,C,F,F2,G,H s
    class I,J,K o
    class D1,E1 m
```

- **Commercial mode:** businesses and institutions with their own sites or fleets.
- **Domestic mode:** organisations that reach homeowners, such as EV dealers, villa developers and solar installers. It never targets individual homeowners.

### 4.3 Tender radar

```mermaid
flowchart LR
    subgraph RADAR["Radar mode"]
        R1["Scope<br/>country, open or last 30 days"] --> R2["Search portals<br/>English and local language"]
        R2 --> R3["Mark tenders already<br/>in the tracker"]
        R3 --> R4["Fit score and<br/>days to closing"]
        R4 --> R5["Dashboard<br/>closing soon, strong fit,<br/>untracked"]
    end
    subgraph GNG["Go / no-go mode"]
        G1["Tender notice<br/>or reference"] --> G2["Checklist<br/>Pass, Risk or Fail"]
        G2 --> G3["Go, Go with conditions<br/>or No-go"]
    end
    R5 -->|Go / no-go| G1
    G3 --> N1["Clarification questions"]
    G3 --> N2["Costing"]
    G3 --> N3["Technical offer"]
    G3 --> N4["Compliance matrix"]
    R5 --> N5["Export tenders .xlsx<br/>weekly scheduled run"]

    classDef s fill:#DBEAFE,stroke:#1D4ED8,color:#0F172A
    classDef o fill:#DCFCE7,stroke:#15803D,color:#0F172A
    class R1,R2,R3,R4,G1,G2 s
    class R5,G3,N1,N2,N3,N4,N5 o
```

### 4.4 Pipeline dashboard

```mermaid
flowchart LR
    A["Tracker<br/>attached, or via<br/>Microsoft 365 / Google Drive"] --> B["Working copy<br/>original never edited"]
    B --> C["pipeline_metrics.py<br/>numbers come only<br/>from the script"]
    C --> D["Dashboard<br/>open, weighted, win rate,<br/>overdue, by stage"]
    D --> E["Draft follow-up email"]
    D --> F["Log update<br/>updated row as a file"]
    D --> G["Weekly manager summary"]
    D --> H["Account brief"]
    A0["No tracker"] --> T["Blank template<br/>or sample data"]

    classDef s fill:#DBEAFE,stroke:#1D4ED8,color:#0F172A
    classDef o fill:#DCFCE7,stroke:#15803D,color:#0F172A
    class A,B,C,A0 s
    class D,E,F,G,H,T o
```

### 4.5 Account brief, offer builder and client financials

```mermaid
flowchart TD
    A["Company name<br/>and site"] --> B["Research 5-10 sources<br/>sites, triggers in the last 12 months,<br/>how it buys, roles to approach"]
    B --> C["Fit score and charger need, est.<br/>matching catalog models"]
    C --> D["Outreach drafts<br/>email, LinkedIn,<br/>other language, follow-up 2"]
    C --> E{"Deck type"}
    E -->|First meeting| F["Intro deck"]
    E -->|Tender or proposal| G["Technical offer"]
    T["Company PPT template<br/>or default template<br/>in company colours"] --> F
    T --> G
    K["Catalog specs<br/>and images"] --> G
    CO["Costing BOQ<br/>and cable sizing"] --> G
    CO --> CF["Client financials<br/>one form: usage, tariffs,<br/>selling price, project life"]
    CF --> S["3 slides<br/>investment summary,<br/>cash position, sensitivity"]
    S --> G
    G --> Q["QA: every slide rendered<br/>and checked"]
    F --> Q
    Q --> P[".pptx ready to edit"]

    classDef s fill:#DBEAFE,stroke:#1D4ED8,color:#0F172A
    classDef i fill:#F1F5F9,stroke:#64748B,color:#0F172A
    classDef o fill:#DCFCE7,stroke:#15803D,color:#0F172A
    class B,C,E,CF,Q s
    class A,T,K,CO i
    class D,F,G,S,P o
```

### 4.6 Costing engine

```mermaid
flowchart TD
    S["Project scope<br/>chargers, cable runs, trench,<br/>sites, approvals"] --> BK{"Which price book?"}
    BK -->|1| B1["Company's own filled book<br/>attached in chat"]
    BK -->|2| B2["Book and country or state<br/>saved at setup"]
    BK -->|3| B3["Picked from the project<br/>location, e.g. Sri Lanka:<br/>South Asia book"]
    B1 --> PK["Country or state picker<br/>sets VAT, duty, labour,<br/>fuel, freight, local costs"]
    B2 --> PK
    B3 --> PK
    PK --> PR["Prices, in priority order<br/>1 per-project changes<br/>2 company overrides<br/>3 Final columns: own price<br/>or reference price"]
    PR --> OR["Each charger's country of origin<br/>CN, EU, US, IN or AU"]
    OR --> DU["Duty by origin sheet<br/>made locally: no duty,<br/>no ocean freight"]
    DU --> RT["Rates sheet<br/>freight, insurance, overheads,<br/>contingency, warranty, bonds,<br/>finance, margin, tax"]
    RT --> CB["Cost build-up<br/>direct cost + logistics and duty<br/>+ overheads + bonds and finance<br/>= cost to company"]
    CB --> SP["Sell price at target margin<br/>margin options 8-20%<br/>local currency with tax"]
    SP --> X1["BOQ .xlsx<br/>live formulas"]
    SP --> X2["Costing dashboard"]
    SP --> X3["Technical offer and<br/>financial slides"]
    X2 -->|Compare brands| S

    classDef q fill:#FEF3C7,stroke:#B45309,color:#0F172A
    classDef s fill:#DBEAFE,stroke:#1D4ED8,color:#0F172A
    classDef o fill:#DCFCE7,stroke:#15803D,color:#0F172A
    class BK q
    class S,B1,B2,B3,PK,PR,OR,DU,RT,CB s
    class SP,X1,X2,X3 o
```

**Own price book:**
- **Download.** "Send me our price book" gives the region book with your country or state already set.
- **Fill it in.** On the Price book sheet, check each row in column J and type your own prices in K and L. You can also change a cost driver, such as copper, wages, fuel, freight or FX, and all the linked prices update.
- **Upload.** When you send it back, the format is checked, your prices are counted by category, and they become your company's default prices.

### 4.7 Product catalog

```mermaid
flowchart LR
    U["Use case<br/>power, vehicles, connector,<br/>approvals, budget"] --> SR["Search 84 models<br/>by power, connector,<br/>maker, origin"]
    SR --> RC["1-3 options with trade-offs<br/>one local or regional brand<br/>and one Chinese brand"]
    RC --> CO["Costing: compare brands<br/>duty follows origin"]
    RC --> OB["Offer builder:<br/>spec rows and images"]
    DSH["New datasheet<br/>PDF or image"] --> EX["Extract specs<br/>no prices"]
    EX --> VA["Validate fields"]
    VA --> OK{"Add these<br/>products?"}
    OK -->|Yes| ST[("Saved to the data store<br/>used by every skill")]
    MC["Manufacturer catalogue<br/>.xlsx"] -.-> RC

    classDef s fill:#DBEAFE,stroke:#1D4ED8,color:#0F172A
    classDef o fill:#DCFCE7,stroke:#15803D,color:#0F172A
    classDef q fill:#FEF3C7,stroke:#B45309,color:#0F172A
    class U,SR,DSH,EX,VA s
    class RC,CO,OB,MC o
    class OK,ST q
```

---

## 5. Inputs checklist

| Input | Needed by | Required? | How to give it |
|---|---|---|---|
| Company name, website, home country and cities | Setup, every skill | Required once | Answer the setup questions |
| Currency, default and minimum margin | Setup, costing | Required once (defaults offered) | Setup questions |
| Target location and mode (commercial / domestic) | Lead finder | Required per run (defaults to home cities) | In the request |
| Country, issuer or tender notice | Tender radar | Required per run (defaults to home country) | In the request, or attach the notice |
| Team pipeline tracker | Pipeline dashboard, tender radar | Required for the pipeline | Attach .xlsx/.csv or connect Microsoft 365 / Google Drive |
| Company name and site | Account brief, offer builder | Required per run | In the request or a dashboard button |
| Project scope: charger models and quantities, cable runs, trench length and surface, sites, approvals | Costing | Required per job | In the request, tender scope or engineer's sheet |
| Usage, electricity tariff, selling price, project life | Client financials | Required per client | One short form |
| Company PowerPoint template | Offer builder | Optional | Attach the .pptx |
| Charger datasheets | Product catalog | Optional | Attach PDF or image |
| Own filled price book | Costing | Optional | Attach the filled .xlsx |
| Profile details: legal name, contacts, registrations, signature, warranty and O&M terms, references | Offers and outreach | Optional (placeholders until given) | Setup or "Update the EV sales company profile" |
| Lead-data connectors | Lead finder, account brief | Optional | Claude's connector settings |

---

## 6. Deliverables

| Deliverable | Format | From |
|---|---|---|
| Dashboard with KPI tiles, breakdowns, rows and next-step buttons | In chat | Every skill |
| Lead list in tracker format | .xlsx | Lead finder |
| Tender list and go/no-go checklist | .xlsx and in chat | Tender radar |
| Pipeline metrics, follow-up emails, weekly manager summary, updated tracker row | In chat and .xlsx | Pipeline dashboard |
| Account brief, outreach email, LinkedIn note, other-language version, follow-up 2 | In chat | Account brief |
| Intro deck | .pptx | Offer builder |
| Technical offer (same order as a standard EPC technical offer) | .pptx | Offer builder |
| BOQ with live formulas, margin options and local-currency price | .xlsx | Costing |
| Investment summary, cash position and sensitivity slides | .pptx slides | Client financials |
| Region price book for your team to fill | .xlsx | Costing / setup |
| Manufacturer catalogue (one sheet per maker, prices by region, duty by origin) | .xlsx | Product catalog |
| Updated lead log and company memory | Data store | Lead finder, account brief, setup, catalog, costing |

---

## 7. Price books and manufacturers

All financial calculations use the bundled region books until the company uploads its own filled copy.

| Book | Currency | Picker on the Region sheet | Tax |
|---|---|---|---|
| Oman | OMR | – | VAT 5% |
| UAE | AED | – | VAT 5% |
| KSA | SAR | – | VAT 15% |
| Middle East | USD | Qatar, Kuwait, Bahrain, Jordan, Egypt, Other | Per country |
| India | INR | – | GST 18% |
| South Asia | USD | Pakistan, Bangladesh, Sri Lanka, Nepal, Bhutan, Maldives, Other | Per country, with local-currency conversion |
| Europe | EUR | 30 countries + Other | Per country, with local-currency conversion |
| UK | GBP | – | VAT 20% |
| USA | USD | 50 states + DC + Other | State + average local sales tax |
| Australia | AUD | 6 states, 2 territories + Other | GST 10% |

Each book holds the same 222 items:
- chargers and accessories;
- software;
- cables and containment;
- switchgear;
- grid connection;
- civil works;
- labour;
- approvals;
- logistics;
- O&M;
- energy add-ons.

Each book also has build-up sheets for labour, cable, logistics and charger pricing, a Rates sheet and a Duty by origin sheet.

| Region | Manufacturers | Models |
|---|---|---|
| China | TELD, Teison | 57 |
| Europe | ABB, Alpitronic | 7 |
| USA | ChargePoint, BTC Power | 6 |
| India | Exicom, Servotech | 8 |
| Australia | Tritium, Evos | 6 |

```mermaid
flowchart LR
    M["Charger made in"] --> CN["China"]
    M --> EU["EU"]
    M --> US["USA"]
    M --> IN["India"]
    M --> AU["Australia"]
    CN --> D["Duty by origin sheet<br/>of the region book"]
    EU --> D
    US --> D
    IN --> D
    AU --> D
    D --> L1["Same market:<br/>no duty, no ocean freight"]
    D --> L2["Imported:<br/>freight + insurance +<br/>duty for that origin"]

    classDef s fill:#DBEAFE,stroke:#1D4ED8,color:#0F172A
    classDef o fill:#DCFCE7,stroke:#15803D,color:#0F172A
    class M,CN,EU,US,IN,AU,D s
    class L1,L2 o
```

Example: in the USA book, China-made chargers pay ≈39% duty, EU-made 10%, India-made 11.5% and Australia-made 14%. US-made chargers (ChargePoint, BTC Power) are local supply.

---

## 8. What the plugin remembers

The data store is a private artifact page with a database. Without database tools, it's an `EV Sales Data.xlsx` workbook attached to each run.

| Record | Holds | Written by | Read by |
|---|---|---|---|
| `config/profile` | Company name, contacts, signature, registrations, template style, logo, references | Setup | Offers, outreach, financials |
| `config/settings` | Currency, home locations, look-back months, margins, region book and country/state, connectors | Setup, lead finder, costing | All skills |
| `leads/<key>` | Every lead ever shown, with signal, source, score, status | Lead finder, account brief | Lead finder (no repeats), account brief |
| `runs/<run_id>` | Each lead finder run: location, mode, counts | Lead finder | Lead finder |
| `products/<id>` | Charger models added from datasheets | Product catalog | Catalog, brief, offers, costing |
| `prices/<code>` | The company's own prices | Costing (price book upload, per-project changes made default) | Costing |

---

## 9. Optional connectors

| Connector | Used for |
|---|---|
| Apollo.io, ZoomInfo, Lusha, Clay | Confirm lead companies, size and location; role-based contacts (each needs its own account) |
| Microsoft 365 or Google Drive | Read the team's pipeline tracker and tender sheet (read-only; Claude sends updated copies) |
| Email tool | Create outreach drafts after you confirm the recipient |
| Scheduling | Weekly tender radar run |

Connectors are set up in Claude's own settings. The plugin never asks for passwords or API keys in chat.

---

## 10. Guardrails

- **No invented facts:** no invented companies, figures, dates, contacts or quotes. Anything a source doesn't give is `not stated`.
- **No private individuals:** they are never searched, listed or profiled. Domestic leads are organisations, and people are named only from official pages or news.
- **Nothing goes out without you:** nothing is sent, submitted or written to shared files. Drafts and file copies only.
- **Costs stay internal:** costs and margins stay out of client documents unless you ask.
- **Prices are references:** reference prices are budget figures with their basis and confidence shown. Get supplier quotes before a bid, especially for anything marked Low.
- **Specs from sources only:** specs come only from datasheets and manufacturer pages, and certifications, approvals or references are never claimed unless they're in the profile.
- **Bids aren't wins:** bids and quotes are never presented as completed projects.
