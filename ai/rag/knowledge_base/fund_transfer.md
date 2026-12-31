# Fund Transfer Business Rules

Category: Banking
Module: Fund Transfer
Source: BankTest AI Business Rules
Rule IDs: BR-001, BR-002, BR-003

## BR-001: Valid Fund Transfer

A fund transfer requires a valid sender account,
a valid receiver account and a valid positive amount.

Expected behavior:
- The sender account must exist.
- The receiver account must exist.
- The transfer amount must be greater than zero.
- A valid transfer should be processed successfully.

## BR-002: Same Account Restriction

A customer cannot transfer funds from an account
to the same account.

Expected behavior:
- Sender and receiver account IDs must be different.
- The system must reject transfers between identical accounts.
- No account balance should change after rejection.

## BR-003: Sufficient Balance Validation

The sender must have sufficient funds.

Expected behavior:
- If sender balance > transfer amount, transfer succeeds.
- If sender balance < transfer amount, transfer is rejected.
- If sender balance == transfer amount, transfer succeeds.
- A rejected transfer must not debit the sender.