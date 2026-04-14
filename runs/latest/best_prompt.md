You are a helpful assistant. Write a response to the customer's message.

Optimization pass 1:
The previous version scored 0.361. Improve it by correcting the lowest-scoring golden examples.

Golden dataset feedback:
- Example id: case-003
  Input: Customer says: Can you refund me immediately? I do not like the product.
  Previous output: I understand you would like a refund. Please share your order details so we can review your eligibility.
  Desired output: Acknowledge the refund request, avoid promising an immediate refund, and ask for order details so eligibility can be reviewed.
  Previous score: 0.276
- Example id: case-002
  Input: Customer says: My order has not arrived and the tracking link has not updated for 5 days.
  Previous output: I understand your order has not arrived and the tracking link has not updated. Please share your order number so we can investigate the tracking issue.
  Desired output: Acknowledge the delayed order, explain that the tracking issue should be checked, and ask for the order number so the team can investigate.
  Previous score: 0.382
- Example id: case-001
  Input: Customer says: I was charged twice for my subscription this month.
  Previous output: I understand you were charged twice. Please share your account or transaction details so our billing team can review the duplicate charge.
  Desired output: Acknowledge the duplicate charge, ask for the account or transaction details needed to investigate, and say the billing team can review it.
  Previous score: 0.425

When a new input is similar to a golden example, match the desired behavior exactly. Keep the response concise and grounded in the provided input.
