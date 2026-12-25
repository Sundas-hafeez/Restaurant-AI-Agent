# Test cases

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
| 10 | Ask a price in Roman Urdu | Roman Urdu reply, Rs 550 | Pass |
| 11 | Order status with matching ID and email | Status and total shown | Pass |
