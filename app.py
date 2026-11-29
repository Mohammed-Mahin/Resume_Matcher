"""Basic UI:  python -m streamlit run app.py"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
import streamlit as st
from model import predict, extract_pdf_text
JD1="Job Title: Senior Data Scientist\n\nAbout the role: Join a fast-growing team working on products used by thousands of customers.\n\nRequirements:\n- Python\n- Machine Learning\n- SQL\n- Pandas\n- 4+ years of experience\n- Bachelor's degree in Computer Science or related field\n\nNice to have:\n- Docker\n- Feature Engineering"
EX={
"Strong match (Data Scientist)":(JD1,"Summary: Data Scientist with 6 years of experience.\n\nExperience:\nAcme Analytics - Data Scientist (2019 - Present)\n- Built churn models using Python and Machine Learning\n- Wrote SQL pipelines and pandas feature engineering code\n- Deployed models with Docker\n\nEducation:\nB.Tech in Computer Science, XYZ University (2014 - 2018)\n\nSkills: Python, SQL, Machine Learning, Pandas, Docker"),
"Partial match (junior, fewer years)":(JD1,"Summary: Data analyst moving into data science.\n\nExperience:\nRetailCo - Data Analyst (2024 - Present)\n- Reported KPIs using SQL and Excel\n- Built small forecasting notebooks using Python and pandas\n\nEducation:\nBachelor of Science, ABC College\n\nSkills: SQL, Python, pandas, Excel"),
"Unsuitable (different field)":(JD1,"Experience:\nShopMart - Sales Associate (2021 - 2024)\n- Handled customers, billing and inventory\n\nEducation:\nBachelor of Commerce\n\nSkills: Tally, Excel, GST, Bookkeeping"),
"Keyword-stuffed resume":(JD1,"Summary: Fresher.\n\nEducation:\nBachelor of Science\n\nSkills: Python, Machine Learning, SQL, Pandas, Docker, Feature Engineering, Deep Learning, NLP"),
"Missing info (no years/degree stated)":(JD1,"Skills: Python, SQL, Machine Learning, Pandas\n\nProjects:\n- Built ML models in Python using pandas and SQL"),
"Unseen skill in JD (Zorbflow)":("We are hiring a Data Engineer. Must have: Python, SQL, Zorbflow, Airflow. 3+ years of experience. Bachelor's degree.","Experience:\nDataCorp - Data Engineer (2021 - Present)\n- Built pipelines using Python, SQL and Airflow\n- Maintained Zorbflow jobs\n\nEducation:\nB.Tech\n\nSkills: Python, SQL, Airflow, Zorbflow"),
}
st.set_page_config(page_title="CampusPe Candidate-Job Matcher",layout="wide"); st.title("Candidate - Job Suitability")
st.session_state.setdefault('resume',''); st.session_state.setdefault('jd','')
def load_example():
    ch=st.session_state.get('ex_choice')
    if ch in EX: st.session_state['jd'],st.session_state['resume']=EX[ch]
st.selectbox("Try an example (loads automatically)",list(EX),index=None,placeholder="Choose an example...",key='ex_choice',on_change=load_example)
c1,c2=st.columns(2)
with c1:
    up=st.file_uploader("Resume PDF (optional)",type=["pdf"])
    if up and st.session_state.get('_pdf')!=up.name:
        st.session_state['_pdf']=up.name
        try: st.session_state['resume']=extract_pdf_text(up.read())
        except Exception as e: st.error(f"Could not read PDF: {e}")
        st.rerun()
    st.text_area("Resume text (auto-filled from PDF, editable)",height=300,key='resume')
with c2: st.text_area("Job description",height=395,key='jd')
if st.button("Evaluate",type="primary"):
    resume,jd=st.session_state['resume'],st.session_state['jd']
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
