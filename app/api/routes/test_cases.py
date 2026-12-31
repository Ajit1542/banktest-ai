
from fastapi import APIRouter, HTTPException

from app.repositories.test_case_repository import (
    get_all_test_cases,
    get_test_case,
    get_approved_test_cases,
    update_test_case_status,
    save_test_cases

)
from ai.requirement_engine.schemas import TestGenerationRequest
from ai.test_generator.test_generation_service import (
    generate_test_cases_from_fsd
)

router = APIRouter(
    prefix="/test-cases",
    tags=["Test Cases"]
)


@router.get("/")
def list_test_cases():
    return get_all_test_cases()


@router.get("/approved")
def list_approved_test_cases():
    return get_approved_test_cases()


@router.get("/{test_case_id}")
def retrieve_test_case(test_case_id: str):
    test_case = get_test_case(test_case_id)

    if test_case is None:
        raise HTTPException(
            status_code=404,
            detail="Test case not found"
        )

    return test_case


@router.post("/{test_case_id}/approve")
def approve_test_case_endpoint(test_case_id: str):

    updated = update_test_case_status(
        test_case_id=test_case_id,
        status="approved"
    )

    if not updated:
        existing = get_test_case(test_case_id)

        if existing is None:
            raise HTTPException(
                status_code=404,
                detail="Test case not found"
            )

        raise HTTPException(
            status_code=409,
            detail=f"Cannot approve test case with status: {existing.status}"
        )

    return get_test_case(test_case_id)


@router.post("/{test_case_id}/reject")
def reject_test_case_endpoint(test_case_id: str):

    updated = update_test_case_status(
        test_case_id=test_case_id,
        status="rejected"
    )

    if not updated:
        existing = get_test_case(test_case_id)

        if existing is None:
            raise HTTPException(
                status_code=404,
                detail="Test case not found"
            )

        raise HTTPException(
            status_code=409,
            detail=f"Cannot reject test case with status: {existing.status}"
        )

    return get_test_case(test_case_id)


@router.post("/generate")
def generate_test_cases_endpoint(
    request: TestGenerationRequest | None = None
):
    try:
        file_path = (
            request.file_path
            if request and request.file_path
            else None
        )

        if file_path:
            result = generate_test_cases_from_fsd(file_path)
        else:
            result = generate_test_cases_from_fsd()

        saved_count = save_test_cases(result.test_cases)

        return {
            "message": "Test cases generated and saved successfully",
            "total_test_cases": result.total_test_cases,
            "saved_test_cases": saved_count,
            "coverage_summary": result.analysis.coverage_summary,
            "test_cases": result.test_cases
        }

    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))