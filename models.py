from pydantic import BaseModel, Field


class SurveyData(BaseModel):
    full_name: str = Field(..., description="Full name of the survey respondent")
    age: int = Field(..., ge=0, le=120, description="Age of the respondent")
    education: str = Field(..., description="Highest education level")
    occupation: str = Field(..., description="Current occupation or job title")
    years_of_experience: int = Field(..., ge=0, description="Total years of professional experience")


class AuditResponse(BaseModel):
    score: int = Field(..., ge=0, le=100, description="Confidence score from 0 to 100")
    is_valid: bool = Field(..., description="Whether the record passes validation")
    conflicts: list[str] = Field(default_factory=list, description="List of detected logical conflicts")
    explanation: str = Field(..., description="Detailed explanation of the audit result")
    suggested_fix: str = Field(..., description="Recommended correction if conflicts exist")
