
import json

from ai.requirement_engine.schemas import TestCase
from app.core.database import get_connection


def _serialize_test_case(test_case: TestCase) -> tuple:
    """Convert a TestCase model into SQLite-compatible values."""

    return (
        test_case.test_case_id,
        test_case.requirement_id,
        test_case.scenario_id,
        test_case.title,
        test_case.description,
        json.dumps(test_case.preconditions),
        json.dumps(test_case.test_data),
        json.dumps(test_case.steps),
        test_case.expected_result,
        test_case.priority,
        test_case.status,
        test_case.execution_status
    )


def _row_to_test_case(row) -> TestCase:
    """Convert a SQLite row into a validated TestCase model."""

    data = dict(row)

    data["preconditions"] = json.loads(data["preconditions"])
    data["test_data"] = json.loads(data["test_data"])
    data["steps"] = json.loads(data["steps"])

    # Remove database-only fields not present in TestCase.
    data.pop("created_at", None)
    data.pop("updated_at", None)

    return TestCase.model_validate(data)


def save_test_case(test_case: TestCase) -> TestCase:
    """Save one test case."""

    query = """
        INSERT INTO test_cases (
            test_case_id,
            requirement_id,
            scenario_id,
            title,
            description,
            preconditions,
            test_data,
            steps,
            expected_result,
            priority,
            status,
            execution_status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    with get_connection() as conn:
        conn.execute(query, _serialize_test_case(test_case))

    return test_case


def save_test_cases(test_cases: list[TestCase]) -> int:
    """Save multiple test cases in one database transaction."""

    if not test_cases:
        return 0

    query = """
        INSERT INTO test_cases (
            test_case_id,
            requirement_id,
            scenario_id,
            title,
            description,
            preconditions,
            test_data,
            steps,
            expected_result,
            priority,
            status,
            execution_status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    values = [
        _serialize_test_case(test_case)
        for test_case in test_cases
    ]

    with get_connection() as conn:
        conn.executemany(query, values)

    return len(test_cases)


def get_test_case(test_case_id: str) -> TestCase | None:
    """Retrieve a test case using its ID."""

    query = """
        SELECT *
        FROM test_cases
        WHERE test_case_id = ?
    """

    with get_connection() as conn:
        row = conn.execute(query, (test_case_id,)).fetchone()

    if row is None:
        return None

    return _row_to_test_case(row)


def get_all_test_cases() -> list[TestCase]:
    """Retrieve all test cases."""

    query = """
        SELECT *
        FROM test_cases
        ORDER BY created_at DESC
    """

    with get_connection() as conn:
        rows = conn.execute(query).fetchall()

    return [_row_to_test_case(row) for row in rows]


def update_test_case_status(
    test_case_id: str,
    status: str
) -> bool:
    """Update the approval status of a test case."""

    if status not in ("approved", "rejected"):
        raise ValueError("Status must be approved or rejected")

    query = """
        UPDATE test_cases
        SET status = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE test_case_id = ?
        AND status = 'pending';
    """

    with get_connection() as conn:
        cursor = conn.execute(query, (status, test_case_id))

    return cursor.rowcount > 0


def get_approved_test_cases() -> list[TestCase]:
    """Retrieve only approved test cases."""

    query = """
        SELECT *
        FROM test_cases
        WHERE status = 'approved'
        ORDER BY created_at DESC
    """

    with get_connection() as conn:
        rows = conn.execute(query).fetchall()

    return [_row_to_test_case(row) for row in rows]
