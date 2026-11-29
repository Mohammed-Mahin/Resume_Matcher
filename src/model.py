"""Features -> model -> predict(resume, job_description)."""
import os, sys, json, io, warnings
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd, joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import HistGradientBoostingClassifier
from parse import compute, DEG_NAME
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MODEL_PATH=os.path.join(ROOT,'models','matcher.joblib')
CLASSES=['Unsuitable','Partially Suitable','Suitable']
SCORE_MEANING=("Score = 100 x (P(Suitable) + 0.5 x P(Partially Suitable)) from the model's class probabilities: 0 = confident mismatch, 50 = borderline/uncertain, "
 "100 = confident strong match. It is NOT a percentage of skills matched. Missing information (e.g. no years stated) is reported as 'unknown', not as a mismatch.")
def feat_df(resumes,jds): return pd.DataFrame([compute(r,j)[0] for r,j in zip(resumes,jds)])
def tfidf_sim(vec,resumes,jds):
    A=vec.transform(resumes); B=vec.transform(jds); return np.asarray(A.multiply(B).sum(1)).ravel()
def make_vec(texts): return TfidfVectorizer(lowercase=True,ngram_range=(1,2),min_df=2,sublinear_tf=True,token_pattern=r"[a-zA-Z0-9+#.]{2,}").fit(texts)
def full_X(resumes,jds,vec):
    X=feat_df(resumes,jds); X['tfidf_sim']=tfidf_sim(vec,resumes,jds); return X
def extract_pdf_text(data):
    from pypdf import PdfReader
    return "\n".join((p.extract_text() or '') for p in PdfReader(io.BytesIO(data)).pages)
NAMES={'m_soft':'mandatory-skill coverage','m_applied':'skills demonstrated in experience','m_listed':'skills only listed (weak evidence)','m_absent':'missing mandatory skills',
 'm_hard':'mandatory skills mentioned','m_related':'related-skill coverage','exp_ratio':'experience vs requirement','exp_gap':'years above/below requirement','res_years':'candidate years',
 'deg_gap':'qualification level gap','tfidf_sim':'overall text similarity','fam_cos':'role-domain alignment','fam_match':'same role family','p_soft':'preferred-skill coverage','stuffing':'keyword-stuffing ratio'}
class Matcher:
    def __init__(self,est,vec,cols,med): self.est,self.vec,self.cols,self.med=est,vec,cols,med
    def predict(self,resume,job_description):
        if not isinstance(resume,str) or not isinstance(job_description,str): raise TypeError("resume and job_description must be strings")
        f,d=compute(resume,job_description); X=pd.DataFrame([f]); X['tfidf_sim']=tfidf_sim(self.vec,[resume],[job_description]); X=X[self.cols].astype(float)
        Xo=pd.concat([X]*(len(self.cols)+1),ignore_index=True)
        for i,c in enumerate(self.cols): Xo.loc[i+1,c]=self.med[c]
        P=self.est.predict_proba(Xo); S=100*(P[:,2]+.5*P[:,1]); p=P[0]; score=float(S[0]); k=int(np.argmax(p))
        imp=sorted(((S[0]-S[i+1],c) for i,c in enumerate(self.cols)),key=lambda t:-abs(t[0]))
        factors=[{'factor':NAMES.get(c,c),'effect_on_score':round(float(x),1)} for x,c in imp if abs(x)>=1.0 and c in NAMES][:4]
        R,J=d['R'],d['J']; info_ok=R['has_sk'] or R['words']>=120; mand=d['mand']; pref=d['pref']
        matched=[r for r,s in mand.items() if s in('applied','listed')]; weak=[r for r,s in mand.items() if s=='listed']
        related=[r for r,s in mand.items() if s=='related']; absent=[r for r,s in mand.items() if s in('absent','related')]
        confirmed=[r for r in absent] if info_ok else []; unverified=[] if info_ok else absent
        jy,ry=J['years'],R['years']
        exp={'required_years':jy,'candidate_years':ry}
        exp['status']='not_specified_in_job' if jy is None else 'unknown_candidate_experience_not_stated' if ry is None else 'meets' if ry>=jy else 'below_requirement'
        if jy is not None and ry is not None: exp['gap_years']=round(ry-jy,1)
        jd_,rd=J['deg'],R['deg']
        qual={'required_level':DEG_NAME[jd_ or 0],'candidate_level':DEG_NAME[rd or 0],
              'status':'not_specified_in_job' if jd_ is None else 'unknown_candidate_qualification_not_stated' if rd is None else 'meets' if rd>=jd_ else 'below_requirement'}
        warn=[]
        if R['words']<40: warn.append("Resume is very short; prediction is unreliable.")
        if J['words']<10 or not mand: warn.append("Job description has no extractable mandatory requirements; prediction is unreliable.")
        if not info_ok and absent: warn.append("Resume has too little structure to confirm missing skills; they are reported as unverified.")
        if ry is None and jy: warn.append("Candidate experience not stated: treated as unknown, not as a mismatch.")
        if float(p.max())<.5: warn.append("Low model confidence: borderline case, human review recommended.")
        oov=[r for r in list(mand)+list(pref) if r not in __import__('taxonomy').ALLSET]
        if oov: warn.append("Requirements outside the skill taxonomy were matched by text/fuzzy search only: "+", ".join(oov))
        txt=(f"{CLASSES[k]} (score {score:.0f}/100, confidence {p.max():.0%}). "
             f"{len(matched)}/{len(mand)} mandatory requirements found ({len([r for r in matched if r not in weak])} demonstrated in experience, {len(weak)} only listed in skills). "
             +(f"Confirmed missing: {', '.join(confirmed)}. " if confirmed else "")+(f"Unverified (resume too sparse): {', '.join(unverified)}. " if unverified else "")
             +f"Experience: {exp['status'].replace('_',' ')}. Qualification: {qual['status'].replace('_',' ')}. "
             +("Main drivers: "+"; ".join(f"{f['factor']} ({f['effect_on_score']:+.0f})" for f in factors)+"." if factors else ""))
        return {'score':round(score,1),'suitability':CLASSES[k],'probabilities':{c:round(float(x),3) for c,x in zip(CLASSES,p)},'confidence':round(float(p.max()),3),
                'confidence_level':'high' if p.max()>=.7 else 'medium' if p.max()>=.5 else 'low','matched_skills':matched,'skills_listed_only_weak_evidence':weak,
                'missing_mandatory_requirements':confirmed,'unverified_requirements':unverified,'related_skill_partial_credit':related,
                'preferred_matched':[r for r,s in d['pref'].items() if s in('applied','listed')],'preferred_missing':[r for r,s in d['pref'].items() if s not in('applied','listed')],
                'experience_assessment':exp,'qualification_assessment':qual,'explanation':txt,'key_factors':factors,'warnings':warn,'score_meaning':SCORE_MEANING}
def default_params():
    p=os.path.join(ROOT,'models','best_params.json')
    return json.load(open(p)) if os.path.exists(p) else dict(max_depth=4,learning_rate=.05,max_iter=200,l2_regularization=1.0,min_samples_leaf=20)
def train_final(df=None,params=None,save=True):
    if df is None:
        from synth import build
        df=build()
    vec=make_vec(list(df.resume)+list(df.jd)); X=full_X(df.resume,df.jd,vec)
    est=HistGradientBoostingClassifier(random_state=0,**(params or default_params())).fit(X,df.label)
    m=Matcher(est,vec,list(X.columns),X.median().to_dict())
    if save: os.makedirs(os.path.dirname(MODEL_PATH),exist_ok=True); joblib.dump(m,MODEL_PATH)
    return m
_M=None
def load():
    global _M
    if _M is None: _M=joblib.load(MODEL_PATH) if os.path.exists(MODEL_PATH) else train_final()
    return _M
def predict(resume,job_description):
    """Returns a JSON-serializable dict. No retraining per call."""
    return load().predict(resume,job_description)
