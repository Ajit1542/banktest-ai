from ai.requirement_engine.schemas import TestScenario


def generate_test_data(scenario: TestScenario) -> dict:
    """
    Generate deterministic banking test data based on the scenario.

    The sample test database contains:
        ACC1001: 25000
        ACC1002: 50000
        ACC1003: 75000
        ACC1004: 0
    """

    description = scenario.scenario.lower()

    test_data = {
        "from_account": "ACC1001",
        "to_account": "ACC1002",
        "amount": 5000,
        "idempotency_key": f"BANKTEST-{scenario.scenario_id}",
    }

    # FR-001: Account validation
    if "sender account does not exist" in description:
        test_data["from_account"] = "ACC9999"
        return test_data

    if "receiver account does not exist" in description:
        test_data["to_account"] = "ACC9999"
        return test_data

    # FR-002: Amount validation
    if "amount is zero" in description:
        test_data["amount"] = 0
        return test_data

    if "amount is negative" in description:
        test_data["amount"] = -500
        return test_data

    if "amount is decimal" in description:
        test_data["amount"] = 500.5
        return test_data

    if "minimum valid amount" in description:
        test_data["amount"] = 1
        return test_data

    # FR-003: Sufficient balance
    if "insufficient balance" in description:
        test_data["amount"] = 30000
        return test_data

    if "equals available balance" in description:
        test_data["amount"] = 25000
        return test_data

    # FR-004: Same account restriction
    if "same account" in description:
        test_data["to_account"] = test_data["from_account"]
        return test_data

    # FR-005: Balance update
    if "sender debit and receiver credit" in description:
        test_data["amount"] = 5000
        test_data["expected_sender_balance"] = 20000
        test_data["expected_receiver_balance"] = 55000
        return test_data

    # FR-006: Transaction record
    if "transaction history" in description:
        test_data["amount"] = 5000
        test_data["expected_transaction_status"] = "SUCCESS"
        return test_data

    # FR-007: Duplicate transaction prevention
    if "replay of the same request" in description:
        test_data["replay_same_request"] = True
        test_data["expected_debit_count"] = 1
        return test_data

    if "same idempotency key" in description:
        test_data["replay_same_request"] = False
        test_data["replay_amount"] = 6000
        test_data["expected_http_status"] = 409
        return test_data

    # Generic fallback for other requirements.
    if scenario.scenario_type == "negative":
        test_data["amount"] = -500

    elif scenario.scenario_type == "boundary":
        test_data["amount"] = 1

    return test_data