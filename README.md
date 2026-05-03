# Client Pulse

Agency clients don't churn because results are bad. They churn because no one told them results were bad until Tuesday's call. Between weekly reports there's silence — and silence in a client relationship reads as incompetence.

Client Pulse monitors client metrics daily, detects the moment something crosses a meaningful threshold, and generates a proactive alert written in plain English. Not a dashboard. Not a scheduled report. The message you send before your client calls you worried.

---

## The problem it solves

A CPA jumps 36% overnight because a new creative A/B test is splitting traffic. The client won't know until Friday's review — three days after the budget started burning. Client Pulse catches it at 8am and sends a message that explains the likely cause and what the team is already watching.

That's the retention play: show the client you're ahead of the problem before they knew there was one.

---

## Setup

**Requirements:** Python 3.11+

```bash
cd client_pulse
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Add your OpenRouter API key to `.env`:

```
OPENROUTER_API_KEY=your_key_here
```

---

## Run it

```bash
python run.py
```

On days with no anomalies, it prints one line and exits. Silence on good days is a feature.

```
No significant changes detected for TechFlow SaaS today. No alert generated.
```

On days with anomalies:

```
============================================================
CLIENT PULSE ALERT
Client:    TechFlow SaaS
Date:      2026-05-02
Anomalies: 3 (2 problems, 1 win)
============================================================

Sarah — heads up before you start the day.

Paid search efficiency dropped hard overnight. Cost per acquisition jumped from $44.80 to $61.20 — 36% above where we were yesterday and well past our $54 ceiling. ROAS (return on ad spend) fell in step, landing at 2.6x against a 3.5x target. The most likely driver is Monday's A/B test: splitting budget between urgency and benefit-based headlines has fragmented volume, and early signals suggest the urgency variant is converting at a lower rate. We're monitoring the split data closely and will pause the underperformer once we have enough signal — likely by tomorrow morning.

Worth noting on the positive side: organic sessions spiked 46% today. Early data, but consistent with the authority content push gaining traction.

Next step: if the urgency creative stays below 2x ROAS through tomorrow, we pause it and consolidate spend behind the benefit-based headline.

============================================================
```

---

## Run tests

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

---

## How it works

Two components, deliberately separate:

**`agent/anomaly_detector.py`** — pure Python, no LLM. Reads today vs yesterday, applies the threshold and percentage-change rules defined in `data/client_profile.json`, returns a structured list of anomalies. Deterministic and fast.

**`agent/message_generator.py`** — takes the anomaly list and full client profile, builds a prompt with all relevant context (creative launches, AEO sentiment, CRO signals, search intent shifts), calls Claude via OpenRouter, returns a message that sounds like a strategist wrote it.

The separation matters: detection is testable and trust-worthy. Generation is where judgment lives. You can unit test the first without mocking the second.

---

## Extend it

Swap `data/metrics.json` for real API calls (GA4, Google Ads API) and this becomes production-grade. The anomaly detection logic and message generation don't change — only the data ingestion layer does.
