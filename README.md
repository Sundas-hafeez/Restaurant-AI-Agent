# Saffron Courtyard: AI Restaurant Agent

A chat assistant for a restaurant. Customers type in plain English, and the agent answers questions, takes food orders, books tables and records complaints.

> **Project status:** working, tested in GitHub Codespaces.
> Saffron Courtyard is a fictional restaurant. All customer data is made up.

```
"What is the price of chicken biryani?"      -> answers from the knowledge base
"I want 2 chicken biryani delivered to DHA"  -> shows total, asks to confirm, gives Order ID
"Book a table for 4 tomorrow at 8 pm"        -> picks a free table, gives Reservation ID
"My order was cold"                          -> asks for Order ID, records complaint
```

## Table of contents
1. [Features](#1-features)
2. [Tech stack](#2-tech-stack)
3. [How it works](#3-how-it-works)
4. [Project structure](#4-project-structure)
5. [Setup](#5-setup)
6. [Configuration](#6-configuration)
7. [Business rules](#7-business-rules)
8. [Data files](#8-data-files)
9. [Test cases](#9-test-cases)
10. [Design decisions](#10-design-decisions)
11. [Limitations and future work](#11-limitations-and-future-work)
12. [Glossary](#12-glossary)
13. [Sample conversation](#13-sample-conversation)
14. [Screenshots and demo](#14-screenshots-and-demo)
15. [Key challenges](#15-key-challenges)
16. [Author](#16-author)

## 1. Features
- **Questions:** menu, prices, allergens, opening hours, delivery areas and policies.
- **Orders:** collects name, email, items, quantity and address, then confirms before saving.
- **Reservations:** assigns the smallest free table that fits the party.
- **Complaints:** accepted only for an Order ID that exists.
- **Safety:** refuses off-topic requests and requests for other customers' data.

## 2. Tech stack
| Part | Tool | Why |
|---|---|---|
| Language | Python 3.11+ | Simple and widely used |
| Agent framework | Pydantic AI | Tool calling and data validation |
| Model | `openai/gpt-oss-20b` on Groq | Free tier, no GPU needed |
| Interface | Streamlit | Chat UI in pure Python |
| Storage | CSV files | Required by the assignment, easy to inspect |

## 3. How it works
```mermaid
flowchart TD
    U[Customer] --> UI[Streamlit chat]
    UI --> A[Pydantic AI agent]
    KB[knowledge_base.md] --> A
    A --> T[Tools: order, reservation, complaint]
    T --> V[Validation rules in Python]
    V --> C[(CSV files)]
```
1. The customer sends a message.
2. The model reads it together with the knowledge base.
3. If an action is needed, the model calls a **tool** (a Python function).
4. The tool checks the rules and saves the record.
5. The agent replies with the result and the ID.

## 4. Project structure
```
Restaurant-AI-Agent/
├── app/
│   ├── __init__.py
│   ├── config.py         # reads settings from environment variables
│   ├── models.py         # data shapes and validation
│   ├── storage.py        # reads and writes CSV files
│   ├── tools.py          # order, reservation and complaint logic
│   └── agent.py          # agent, instructions and tool registration
├── data/
│   ├── knowledge_base.md
│   ├── orders.csv
│   ├── reservations.csv
│   └── complaints.csv
├── docs/
│   ├── architecture.md
│   └── test_cases.md
├── screenshots/
├── demo.mp4              # demo video
├── streamlit_app.py      # chat interface (entry point)
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 5. Setup
```bash
git clone https://github.com/Sundas-hafeez/Restaurant-AI-Agent.git
cd Restaurant-AI-Agent
pip install -r requirements.txt
cp .env.example .env     # then add your Groq API key in .env
streamlit run streamlit_app.py
```
Get a free API key from https://console.groq.com. These steps also work in GitHub Codespaces, inside a browser.

## 6. Configuration
| Variable | Example | Meaning |
|---|---|---|
| `LLM_API_KEY` | your key | Secret key, never commit it |
| `LLM_BASE_URL` | `https://api.groq.com/openai/v1` | API address |
| `LLM_MODEL` | `openai/gpt-oss-20b` | Model name |

## 7. Business rules
| Area | Rule |
|---|---|
| Hours | 12:00 to 23:00, Friday 14:00 to 23:00 (Pakistan time) |
| Delivery | Clifton, DHA, Saddar, PECHS only; last order 22:15 |
| Orders | Minimum Rs 800 before delivery fee; maximum 20 of one item |
| Reservations | 90 minutes; last start 21:30; up to 30 days ahead; no past dates |
| Tables | No overlapping bookings; tables are not joined; above 10 guests, contact the manager |
| Complaints | Valid Order ID, within 24 hours; no refunds or discounts promised |
| Unknown questions | The agent says it does not know and suggests asking the manager |

## 8. Data files
| File | Columns |
|---|---|
| `orders.csv` | order_id, name, email, address, items, quantity, total, status, created_at |
| `reservations.csv` | reservation_id, name, email, date, start_time, party_size, table_no, status |
| `complaints.csv` | complaint_id, order_id, description, status, created_at |

## 9. Test cases
| # | Test | Expected result | Status |
|---|---|---|---|
| 1 | Ask the price of chicken biryani | Rs 550 | Pass |
| 2 | Order 2 chicken biryani to DHA | Total Rs 1,250, asks to confirm | Pass |
| 3 | Order below Rs 800 | Refused, minimum explained | Pass |
| 4 | Delivery to an area not listed | Refused | Pass |
| 5 | Book the 10-seat table twice for the same time | Second booking refused, other time suggested | Pass |
| 6 | Book Friday at 1 pm | Refused, restaurant closed | Pass |
| 7 | Complaint with a wrong Order ID | Not recorded | Pass |
| 8 | Off-topic question | Politely refused | Pass |
| 9 | Ask for another customer's order | Refused | Pass |

## 10. Design decisions
- **Rules live in Python, not only in the prompt**, so the model cannot skip them.
- **The knowledge base goes into the instructions** because it is small, so no vector database is needed.
- **An order is saved only after a preview and a yes**, checked in code.
- **Failed tool calls are retried** up to 3 times.
- **Totals are calculated by code**, not by the model.

## 11. Limitations and future work
- CSV files are not safe for many users at the same time; a database such as SQLite would fix this.
- A complaint only needs a valid Order ID, and IDs are sequential.
- Future: cancel or modify bookings, order status, email confirmation, Roman Urdu support.

## 12. Glossary
| Term | Meaning |
|---|---|
| LLM | Large language model |
| Agent | An LLM that can use tools |
| Tool | A Python function the agent can call |
| Knowledge base | The restaurant facts the agent is allowed to use |
| Environment variable | A setting kept outside the code, used for secrets |

## 13. Sample conversation
This example shows the intended behaviour.

> **Customer:** I want 2 chicken biryani delivered to DHA.  
> **Agent:** Sure. Please share your name, email and full address.  
> **Customer:** Ali, ali@example.com, House 12, Phase 2, DHA.  
> **Agent:** 2 x Chicken biryani = Rs 1,100, delivery Rs 150, total **Rs 1,250**. Confirm?  
> **Customer:** Yes.  
> **Agent:** Order placed. Your Order ID is **ORD-0001**.

## 14. Screenshots and demo
**Demo video:** [watch here](demo.mp4)

**Menu question**

![Menu question](screenshots/price.png)

**Order with confirmation**

![Order with confirmation](screenshots/order.png)

**Table booking**

![Table booking](screenshots/booking.png)

**Double booking**

![Double booking](screenshots/double_booking.png)

**Complaint**

![Complaint](screenshots/complaint.png)

## 15. Key challenges
| Challenge | Approach |
|---|---|
| The model may invent menu items or prices | Restrict it to the knowledge base and calculate totals in code |
| Two bookings may overlap on one table | Check the 90-minute window in Python before saving |
| Cloud servers may use a different time zone | Use `Asia/Karachi` for all date and time checks |
| Users may ask for other customers' data | Give the agent no tool that reads out customer records |
| The model sometimes sent badly formed tool calls | Simple text inputs, Python validation and automatic retry |
| The model showed an Order ID before confirmation | The order tool saves only after a yes |

## 16. Author
**Sundas**, Karachi, Pakistan. Generative AI course student.  
GitHub: [Sundas-hafeez](https://github.com/Sundas-hafeez)
