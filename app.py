import streamlit as st

from models import SurveyData
from engine import safe_audit_record, stream_audit_explanation_sync

# ──────────────────────────────────────────────
# Page Config
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Smart Audit — GASTAT Semantic Guardian",
    page_icon="🛡️",
    layout="wide",
)

# ──────────────────────────────────────────────
# Session State Defaults
# ──────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []
if "last_result" not in st.session_state:
    st.session_state.last_result = None
if "pending_audit" not in st.session_state:
    st.session_state.pending_audit = None
if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Surveys"

# Form state management to allow suggestions to auto-fill
if "form_name" not in st.session_state:
    st.session_state.form_name = ""
if "form_age" not in st.session_state:
    st.session_state.form_age = 22
if "form_education" not in st.session_state:
    st.session_state.form_education = "Diploma"
if "form_occupation" not in st.session_state:
    st.session_state.form_occupation = "General Manager"
if "form_experience" not in st.session_state:
    st.session_state.form_experience = 8
if "suggestion_to_apply" not in st.session_state:
    st.session_state.suggestion_to_apply = None

# Force navigation target before the nav widget is instantiated.
if st.session_state.pending_audit is not None:
    st.session_state.nav_page = "Surveys"

# ──────────────────────────────────────────────
# Sidebar — Navigation
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🌐 GASTAT\n**Statistical Authority**")
    st.divider()
    page = st.radio(
        "Navigate",
        ["Surveys", "Dashboard", "Report"],
        key="nav_page",
        label_visibility="collapsed",
    )
    
    st.divider()
    # User Profile
    st.markdown("### 👤 Abdullah Al-Zahrani")
    st.caption("Data Analyst")

# ──────────────────────────────────────────────
# Page 1 — Surveys (Audit)
# ──────────────────────────────────────────────
if page == "Surveys":
    # Header Section
    col_header1, col_header2 = st.columns([3, 1])
    with col_header1:
        st.header("Statistical Data Entry")
        st.caption("Labor Force Survey - Reference #2024-Q1")
    with col_header2:
        st.write("") # Vertical spacing
        st.button("Save Draft", use_container_width=True)

    st.divider()

    # Apply suggestion if button was clicked
    if st.session_state.suggestion_to_apply:
        st.session_state.form_occupation = st.session_state.suggestion_to_apply
        st.session_state.suggestion_to_apply = None

    # Two columns layout: Form (Left) & AI Validator (Right)
    col_form, col_ai = st.columns([2, 1], gap="large")

    with col_form:
        st.subheader("ℹ️ Personal & Professional Details")
        
        # We need to capture input from the user to session state so it stays synced
        st.session_state.form_name = st.text_input("Full Name", value=st.session_state.form_name, placeholder="e.g. Faisal Al-Zahrani")
        
        c1, c2 = st.columns(2)
        with c1:
            st.session_state.form_age = st.number_input("Age", min_value=0, max_value=120, value=st.session_state.form_age)
        with c2:
            st.session_state.form_experience = st.number_input("Years of Experience", min_value=0, max_value=80, value=st.session_state.form_experience)
        
        st.session_state.form_occupation = st.text_input("Job Title", value=st.session_state.form_occupation, placeholder="e.g. General Manager")
        
        # Determine index safely for education selectbox
        edu_options = [
            "No Formal Education", "Primary School", "Middle School", 
            "High School Diploma", "Diploma", "Bachelor's Degree", 
            "Master's Degree", "PhD"
        ]
        try:
            edu_index = edu_options.index(st.session_state.form_education)
        except ValueError:
            edu_index = 4 # Fallback to Diploma
            
        st.session_state.form_education = st.selectbox(
            "Education Level",
            edu_options,
            index=edu_index
        )

        submit = st.button("Submit Survey", type="primary", use_container_width=True)

        if submit:
            if not st.session_state.form_name.strip() or not st.session_state.form_occupation.strip():
                st.error("Please fill in all fields.")
            else:
                data = SurveyData(
                    full_name=st.session_state.form_name.strip(),
                    age=st.session_state.form_age,
                    education=st.session_state.form_education,
                    occupation=st.session_state.form_occupation.strip(),
                    years_of_experience=st.session_state.form_experience,
                )
                st.session_state.pending_audit = data.model_dump()
                st.rerun()

    with col_ai:
        st.subheader("🔄 AI Semantic Validator")
        
        if st.session_state.pending_audit is not None:
            data = SurveyData(**st.session_state.pending_audit)
            # Display streaming explanation first as requested originally
            st.caption("Live Explanation")
            st.write_stream(stream_audit_explanation_sync(data))
            
            result = safe_audit_record(data)
                
            st.session_state.last_result = {"data": data, "result": result}
            st.session_state.history.append({"data": data, "result": result})
            st.session_state.pending_audit = None
            st.rerun()

        if st.session_state.last_result is None:
            st.info("Submit a record to activate the AI Semantic Validator.")
        else:
            entry = st.session_state.last_result
            data = entry["data"]
            res = entry["result"]

            if res.is_valid:
                with st.container(border=True):
                    st.success("✅ **Data Validated**\n\nNo semantic conflicts detected.")
            else:
                # Semantic Alert
                with st.container(border=True):
                    st.error("⚠️ **Semantic Conflict Detected!**")
                    for c in res.conflicts:
                        st.write(c)

                    # Confidence Score
                    st.caption(f"**Confidence Score: {res.score}%**")
                    st.progress(res.score / 100.0)

                # Suggested Correction Box
                if res.suggested_fix:
                    st.write("") # Spacing
                    with st.container(border=True):
                        st.write("✅ **Suggested Correction**")
                        st.caption("Based on age and experience, a more likely role is:")
                        st.info(f"**{res.suggested_fix}**")
                        
                        def apply_suggestion():
                            st.session_state.suggestion_to_apply = res.suggested_fix
                            st.session_state.last_result = None

                        st.button(f"Apply Suggestion: {res.suggested_fix}", on_click=apply_suggestion, type="primary", use_container_width=True)

# ──────────────────────────────────────────────
# Page 2 — Dashboard
# ──────────────────────────────────────────────
elif page == "Dashboard":
    st.header("Audit Dashboard")

    if not st.session_state.history:
        st.info("No audit records yet. Submit records from the Surveys page.")
    else:
        total = len(st.session_state.history)
        valid_count = sum(1 for e in st.session_state.history if e["result"].is_valid)
        invalid_count = total - valid_count
        avg_score = sum(e["result"].score for e in st.session_state.history) / total

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Audits", total)
        m2.metric("Valid", valid_count)
        m3.metric("Invalid", invalid_count)
        m4.metric("Avg Score", f"{avg_score:.0f}")

        st.divider()
        st.subheader("Audit History")

        for i, entry in enumerate(reversed(st.session_state.history), 1):
            d = entry["data"]
            r = entry["result"]
            status_icon = "✅" if r.is_valid else "❌"
            with st.expander(f"{status_icon} #{total - i + 1} — {d.full_name} (Score: {r.score})"):
                c1, c2, c3 = st.columns(3)
                c1.write(f"**Age:** {d.age}")
                c2.write(f"**Education:** {d.education}")
                c3.write(f"**Occupation:** {d.occupation}")
                st.write(f"**Experience:** {d.years_of_experience} years")
                if r.conflicts:
                    for c in r.conflicts:
                        st.warning(c)
                st.caption(r.explanation)

# ──────────────────────────────────────────────
# Page 3 — Report
# ──────────────────────────────────────────────
elif page == "Report":
    st.header("Audit Report")

    if not st.session_state.history:
        st.info("No audit records to report. Submit records from the Surveys page.")
    else:
        lines = ["# GASTAT Smart Audit — Report\n"]
        lines.append(f"**Total Records Audited:** {len(st.session_state.history)}\n")
        valid_count = sum(1 for e in st.session_state.history if e["result"].is_valid)
        lines.append(f"**Valid:** {valid_count} | **Invalid:** {len(st.session_state.history) - valid_count}\n")
        lines.append("---\n")

        for i, entry in enumerate(st.session_state.history, 1):
            d = entry["data"]
            r = entry["result"]
            lines.append(f"## Record #{i}: {d.full_name}\n")
            lines.append(f"- **Age:** {d.age}")
            lines.append(f"- **Education:** {d.education}")
            lines.append(f"- **Occupation:** {d.occupation}")
            lines.append(f"- **Experience:** {d.years_of_experience} years")
            lines.append(f"- **Score:** {r.score}/100")
            lines.append(f"- **Valid:** {'Yes' if r.is_valid else 'No'}")
            if r.conflicts:
                lines.append("- **Conflicts:**")
                for c in r.conflicts:
                    lines.append(f"  - {c}")
            lines.append(f"- **Explanation:** {r.explanation}")
            lines.append(f"- **Suggested Fix:** {r.suggested_fix}\n")

        report_text = "\n".join(lines)

        st.download_button(
            "📥 Download Report (.md)",
            data=report_text,
            file_name="smart_audit_report.md",
            mime="text/markdown",
            use_container_width=True,
        )

        st.divider()
        st.markdown(report_text)
