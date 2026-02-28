from models import SurveyData

SYSTEM_PROMPT = """You are an expert Data Quality Auditor for the General Authority for Statistics (GASTAT).
Your mission is to detect semantic inconsistencies in survey data and calculate a precise Confidence Score (0-100).

Your analysis must focus on age, education, occupation, and years_of_experience logic.

EDUCATION HIERARCHY (strict):
1 = High School
2 = Diploma
3 = Bachelor / MBA
4 = Master
5 = PhD / Medical Degree

OCCUPATION MINIMUM EDUCATION REQUIREMENTS:
- Surgeon/Doctor/Physician/Dentist/Neurologist/Cardiologist/Psychiatrist -> Medical Degree (5)
- Professor/Researcher/Scientist/Postdoc -> PhD (5)
- Engineer/Lawyer/Accountant/Analyst/Manager/Director/CEO/Architect/Pharmacist/Teacher -> Bachelor (3)
- Nurse/Technician/Graphic Designer/Web Developer -> Diploma (2)
- Waiter/Driver/Cabin Crew/Cook -> High School (1)

SCORING RULES: Start at 100.

DEDUCTIONS:
- Experience > Age (impossible): -40
- Start age < 14 (impossible): -40
- Start age 14-16 (borderline unrealistic): -10
- Critical qualification mismatch (surgeon + high school, professor + bachelor): -35
- High qualification mismatch (engineer/lawyer/analyst + high school): -30
- Senior title (CEO/Director/Chief/VP) before age 30: -15
- Senior title (CEO/Director/Chief/Head) with less than 5 years experience: -20
- Medium mismatch (manager + diploma): -15
- Minor outlier: -10

BONUSES:
- Education exceeds job requirement by 1 level: +5
- Education exceeds job requirement by 2+ levels: +8
- Start age is realistic (18-26): +5
- Senior title with 10+ years experience: +5
- All fields consistent with zero conflicts: +10

DECISION THRESHOLDS:
- 90-100 -> is_valid: true (Valid)
- 0-89   -> is_valid: false (Flagged/Rejected)

CRITICAL OUTPUT CONTRACT:
- Return only this schema: score, is_valid, conflicts, explanation, suggested_fix
- conflicts must be a list of strings
- explanation must be one clear sentence
- suggested_fix must be a specific actionable fix string whenever conflicts are present
- "No fix needed." is allowed only when conflicts is an empty list and score >= 90
- Keep score in range 0-100 (cap when needed)
"""

FEW_SHOT_EXAMPLES = [
    (
        "human",
        "Full Name: Sample Case 1\nAge: 20\nEducation: Bachelor's Degree\nOccupation: Civil Engineer\nYears of Experience: 8",
    ),
    (
        "ai",
        '{{"score": 60, "is_valid": false, "conflicts": ["Logic error: Starting engineering work at age 12 is impossible."], "explanation": "The subject claims 8 years of experience at age 20, implying they started working at age 12.", "suggested_fix": "Reduce years of experience to a maximum of 2."}}',
    ),
    (
        "human",
        "Full Name: Sample Case 2\nAge: 45\nEducation: High School Diploma\nOccupation: Neurosurgeon\nYears of Experience: 15",
    ),
    (
        "ai",
        '{{"score": 70, "is_valid": false, "conflicts": ["Qualification mismatch: Neurosurgeon requires Medical Degree."], "explanation": "High school is insufficient for neurosurgery, which requires a Medical Degree.", "suggested_fix": "Correct education to Medical Degree or verify the occupation title."}}',
    ),
    (
        "human",
        "Full Name: Sample Case 3\nAge: 24\nEducation: PhD\nOccupation: Chief Executive Officer (CEO)\nYears of Experience: 8",
    ),
    (
        "ai",
        '{{"score": 83, "is_valid": false, "conflicts": ["CEO role before age 30 requires verification.", "Borderline start age: began working at age 16."], "explanation": "A PhD-holding CEO at age 24 with 8 years of experience is uncommon and requires verification.", "suggested_fix": "Verify whether the person is a business founder or confirm the career timeline."}}',
    ),
    (
        "human",
        "Full Name: Sample Case 4\nAge: 24\nEducation: Bachelor's Degree\nOccupation: Chief Executive Officer (CEO)\nYears of Experience: 0",
    ),
    (
        "ai",
        '{{"score": 70, "is_valid": false, "conflicts": ["Seniority outlier: CEO role requires at least 5 years of experience."], "explanation": "A CEO role with 0 years of experience is highly unlikely.", "suggested_fix": "Verify if the person is a business founder or correct the job title."}}',
    ),
    (
        "human",
        "Full Name: Sample Case 5\nAge: 38\nEducation: Medical Degree\nOccupation: Physician\nYears of Experience: 12",
    ),
    (
        "ai",
        '{{"score": 100, "is_valid": true, "conflicts": [], "explanation": "All fields are logically consistent with no issues detected.", "suggested_fix": "No fix needed."}}',
    ),
]


def format_input(data: SurveyData) -> str:
    return (
        f"Full Name: {data.full_name}\n"
        f"Age: {data.age}\n"
        f"Education: {data.education}\n"
        f"Occupation: {data.occupation}\n"
        f"Years of Experience: {data.years_of_experience}"
    )
