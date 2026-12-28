# GTM Pipeline Kit

A local first GTM pipeline tool. It turns a target account list into scored outreach kits, tracks stages in a local log, and computes funnel metrics from real logs only. It never sends email or contacts anyone.

## What it does

- Reads CSV or JSON account lists with company, website, segment, persona, public_signal, signal_url, signal_date, and notes.
- Scores each account from 0 to 100 with an explicit rubric.
- Writes a why now line, one evidence backed hook with a source citation, one discovery question, and a 3 touch email sequence.
- Tracks stages: drafted, approved, sent, replied, meeting, won, lost.
- Computes funnel metrics from the stage log.
- Works offline. OpenRouter drafting is optional and only runs when OPENROUTER_API_KEY is set.

## One command demo

```bash
python -m gtmkit generate --input data/accounts.csv --output examples/out
```

Then seed and read demo funnel metrics:

```bash
python -m gtmkit seed-demo --accounts data/accounts.csv --output examples/out
python -m gtmkit metrics --log examples/out/demo_pipeline_log.jsonl
```

## Sample output

```text
# GreyLabs AI outreach kit

## Fit score

**90/100**

- ICP fit: 20/20
- Signal recency: 10/20
- Persona clarity: 20/20
- Evidence quality: 20/20
- Wedge fit: 20/20

## Why now

GreyLabs AI posted a public signal on 2026-07-04. That is the reason to start the conversation now. Source: https://greylabs.ai/blog/q1-fy27-biggest-quarter-yet

## Evidence backed hook

GreyLabs AI's public signal points to a delivery gap: GreyLabs AI published a Q1 FY27 update on 2026-07-04 reporting 56 percent Live ARR growth in June, 2.2x voice AI minutes month over month, 21 new enterprise logos, and 30 plus deployments live. A useful first conversation can test whether the team needs a builder who can sit with customers, ship integrations, and feed field learning back into product. Arya's relevant proof: CardDesk captured 500 plus leads across two live exhibitions, and QueryScope answered 18 held out text to SQL questions with deterministic SQL.

Citation: https://greylabs.ai/blog/q1-fy27-biggest-quarter-yet (2026-07-04)

Hook verified: yes
```

## Pipeline files in examples/out

- accounts.csv: the 10 account sample.
- pipeline_board.csv: stage view for the accounts.
- tracker_schema.md: tracker field definitions.
- One markdown outreach kit per account.
- index.md: score and stage board.
- demo_pipeline_log.jsonl: clearly labeled demo stage log.
- funnel_metrics.md: metrics computed from the demo log.

## Stage tracking

```bash
python -m gtmkit stage --log examples/out/pipeline.jsonl --company "GreyLabs AI" --to approved --note "Reviewed and approved"
python -m gtmkit metrics --log examples/out/pipeline.jsonl --output examples/out/funnel_metrics.md
```

## Proof

- Scoring rubric is explicit and deterministic. See gtmkit/scoring.py.
- Citation handling rejects missing or invalid URLs and dates. See gtmkit/signals.py.
- Stage changes are append only JSONL. See gtmkit/pipeline.py.
- Funnel math is computed from the log only. See tests/test_pipeline.py.
- No send path exists in the codebase. See tests/test_no_send.py.
- Offline tests pass with pytest.

## Proof points used in outreach

- CardDesk: offline first exhibition lead capture CRM, 500 plus leads at two live exhibitions.
- QueryScope: deterministic text to SQL, no LLM, 100 percent on 18 held out questions.
- AI Intern at BillMart FinTech: 87 percent intent accuracy and about 80 percent routine support automated across 8 products.
- Public teardowns of Paytm and Eternal/Blinkit.

## Notes

Every hook is built only when the account has a valid source URL and ISO date. Some job board dates came from search index metadata and need a quick check on the live page before real outreach. The account list is research, not a contacted list. Demo metrics are labeled as demo and are not real outreach results. No email was sent to anyone.
## License

MIT. See LICENSE.
