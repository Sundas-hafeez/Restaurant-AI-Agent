# Saffron Courtyard: AI Restaurant Agent

A chat agent for a restaurant. It answers from a knowledge base, takes food orders, books tables, records complaints and checks order status, in English or Roman Urdu.

**Stack:** Python · Pydantic AI · Streamlit · CSV storage · Groq (`openai/gpt-oss-20b`)

**[▶ Watch the demo video](demo.mp4)**

🚀 [Try the Live App – Saffron Courtyard](https://restaurant-ai-agent-xm3rgjxefeknww5mtybofp.streamlit.app)

![Order with confirmation](screenshots/order.png)

## Features

| Area | What it does |
|---|---|
| Questions | Menu, prices, allergens, hours, delivery areas and policies |
| Orders | Shows the total, saves only after "yes", gives an Order ID |
| Reservations | 90-minute slots, no overlaps, suggests another time |
| Complaints | Accepted only for a real Order ID |
| Order status | Needs a matching Order ID and email |
| Language | English and Roman Urdu |
| Safety | Refuses off-topic requests and protects customer records |

## Architecture

```mermaid
flowchart LR
  U[Customer] --> UI[Streamlit chat]
  UI --> A[Pydantic AI agent]
  A <--> M[Groq model]
  KB[(knowledge_base.md)] --> A
  A -->|tools| R[Python rules and validation]
  R --> CSV[(CSV files)]
```

## How it works

1. The customer types a message.
2. The agent reads it with its instructions and the knowledge base.
3. For an action, the model calls a Python tool.
4. The tool validates the input and applies the restaurant rules.
5. The record is saved and the reply shows the ID.

## Code walkthrough

| File | Responsibility |
|---|---|
| [`app/agent.py`](app/agent.py) | Instructions, model and tools |
| [`app/tools.py`](app/tools.py) | Business rules |
| [`app/models.py`](app/models.py) | Input validation |
| [`app/storage.py`](app/storage.py) | CSV files and record IDs |
| [`app/config.py`](app/config.py) | Environment settings |
| [`streamlit_app.py`](streamlit_app.py) | Chat screen and retry |

## Setup

You need Python 3.11+ and a free [Groq API key](https://console.groq.com/keys).

```bash
git clone https://github.com/Sundas-hafeez/Restaurant-AI-Agent.git
cd Restaurant-AI-Agent
pip install -r requirements.txt
cp .env.example .env      # Windows: copy .env.example .env
streamlit run streamlit_app.py
```

Put your key in `.env` as `LLM_API_KEY`. The `.env` file is never committed.

## Screenshots

| Menu question | Table booking |
|---|---|
| ![Menu](screenshots/price.png) | ![Booking](screenshots/booking.png) |

| Double booking | Complaint |
|---|---|
| ![Double booking](screenshots/double_booking.png) | ![Complaint](screenshots/complaint.png) |

| Roman Urdu | Order status |
|---|---|
| ![Roman Urdu](screenshots/roman_urdu.png) | ![Order status](screenshots/order_status.png) |

## Tests

Automatic tests cover the business rules; chat behaviour was tested by hand ([test table](docs/test_cases.md)).

```bash
pip install pytest
python -m pytest -v
```

## Challenges solved

| Problem | Fix |
|---|---|
| The model sent badly formed tool calls | Simple text inputs, validation and retry |
| The model showed an Order ID before confirmation | The order tool saves only after "yes" |
| The model suggested unavailable times | Only times checked by code are suggested |

## Limits

- CSV files suit a demo; a real app needs a database.
- There is no login; a complaint needs only a valid Order ID.
- Next: order cancellation and email confirmation.

All restaurant and customer data is made up.

**Author:** [Sundas](https://github.com/Sundas-hafeez), Karachi
