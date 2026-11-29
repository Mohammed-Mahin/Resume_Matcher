"""Basic UI:  streamlit run app.py"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
import streamlit as st
from model import predict, extract_pdf_text
st.set_page_config(page_title="CampusPe Candidate-Job Matcher",layout="wide"); st.title("Candidate - Job Suitability")
c1,c2=st.columns(2)
with c1:
    up=st.file_uploader("Resume PDF (optional)",type=["pdf"]); txt=extract_pdf_text(up.read()) if up else ""
    resume=st.text_area("Resume text (auto-filled from PDF, editable)",value=txt,height=300,key=f"r{bool(txt)}{hash(txt)}")
with c2: jd=st.text_area("Job description",height=370)
if st.button("Evaluate",type="primary"):
    if not resume.strip() or not jd.strip(): st.error("Provide both a resume and a job description.")
    else:
        r=predict(resume,jd); a,b,c=st.columns(3); a.metric("Matching score (0-100)",r['score']); b.metric("Suitability",r['suitability']); c.metric("Confidence",f"{r['confidence']:.0%} ({r['confidence_level']})")
        st.subheader("Explanation"); st.write(r['explanation'])
        for w in r['warnings']: st.warning(w)
        x,y=st.columns(2)
        with x:
            st.subheader("Matched skills"); st.write(", ".join(r['matched_skills']) or "none")
            st.caption("Listed only (weak evidence): "+(", ".join(r['skills_listed_only_weak_evidence']) or "none"))
            st.subheader("Missing mandatory requirements (confirmed)"); st.write(", ".join(r['missing_mandatory_requirements']) or "none")
            st.subheader("Unverified (missing information, not a mismatch)"); st.write(", ".join(r['unverified_requirements']) or "none")
        with y:
            st.subheader("Experience assessment"); st.json(r['experience_assessment']); st.subheader("Qualification assessment"); st.json(r['qualification_assessment'])
        st.caption(r['score_meaning']); st.download_button("Download JSON",json.dumps(r,indent=2),"prediction.json")
