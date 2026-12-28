# Tracker schema

| Field | Type | Notes |
|---|---|---|
| company | text | Target account name |
| website | text | Public website or source page |
| persona | text | Buyer or hiring persona |
| stage | enum | drafted, approved, sent, replied, meeting, won, lost |
| fit_score | integer | 0 to 100 from the scoring rubric |
| signal_url | url | Cited public signal |
| signal_date | date | YYYY-MM-DD |
| last_touch_date | date | Last outreach or reply date |
| next_action | text | Next concrete step |
| owner | text | Person responsible |
| notes | text | Evidence and context |
