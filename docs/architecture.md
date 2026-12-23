# Architecture

```mermaid
flowchart TD
    U[Customer] --> UI[Streamlit chat]
    UI --> A[Pydantic AI agent]
    KB[knowledge_base.md] --> A
    A --> T[Tools: order, reservation, complaint]
    T --> V[Validation rules in Python]
    V --> C[(CSV files)]
```
