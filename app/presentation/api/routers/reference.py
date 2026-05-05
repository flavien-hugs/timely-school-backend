from fastapi import APIRouter

from app.domain.entities import SchoolType
from app.presentation.api.schemas import SchoolTypeResponse

router = APIRouter(prefix="/reference", tags=["reference"])

_SCHOOL_TYPE_LABELS: dict[SchoolType, str] = {
    SchoolType.COLLEGE: "Collège",
    SchoolType.LYCEE: "Lycée",
    SchoolType.GROUPE_SCOLAIRE: "Groupe scolaire",
}


@router.get("/school-types", response_model=list[SchoolTypeResponse])
def list_school_types() -> list[SchoolTypeResponse]:
    return [
        SchoolTypeResponse(value=t.value, label=_SCHOOL_TYPE_LABELS[t])
        for t in SchoolType
    ]
