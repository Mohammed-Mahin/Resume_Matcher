"""Unstructured resume / JD parsing (regex + section segmentation + fuzzy matching). Stateless, no training."""
import re, functools, difflib
from taxonomy import *
REF_YEAR = 2026
HEADS = {'summary':'summary','profile':'summary','objective':'summary','about me':'summary','skills':'skills','technical skills':'skills','key skills':'skills',
 'core competencies':'skills','experience':'experience','work experience':'experience','professional experience':'experience','employment history':'experience',
 'work history':'experience','education':'education','academic background':'education','projects':'projects','certifications':'other','achievements':'other'}
HRE = re.compile(r'^\s*('+'|'.join(sorted(map(re.escape,HEADS),key=len,reverse=True))+r')\s*(?::|$)\s*(.*)$',re.I)
def split_sections(text):
    secs={'top':[]}; cur='top'
    for line in text.splitlines():
        m=HRE.match(line)
        if m:
            cur=HEADS[m.group(1).lower()]; secs.setdefault(cur,[])
            if m.group(2).strip(): secs[cur].append(m.group(2))
        else: secs[cur].append(line)
    return {k:'\n'.join(v) for k,v in secs.items()}
DEG=[(4,r'\bph\.?d\b|\bdoctorate\b'),(3,r"\bmaster(?:'?s)?\b|\bm\.?tech\b|\bm\.?sc\b|\bmba\b|\bmca\b"),
     (2,r"\bbachelor(?:'?s)?\b|\bb\.?tech\b|\bb\.?sc\b|\bbca\b|\bb\.?com\b|\bbba\b"),(1,r'\bdiploma\b')]
DEG_NAME={0:'none/unspecified',1:'diploma',2:'bachelor',3:'master',4:'phd'}
def degree_levels(text): return [l for l,p in DEG if re.search(p,text,re.I)]
YRS=re.compile(r'(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\b',re.I)
RNG=re.compile(r'\b((?:19|20)\d\d)\s*(?:-|–|—|to)\s*((?:19|20)\d\d|present|current|now)\b',re.I)
def _tok(t): return [x.rstrip('.') for x in re.findall(r"[a-z0-9][a-z0-9+#./-]*",t.lower())]
@functools.lru_cache(maxsize=None)
def parse_resume(text):
    sec=split_sections(text); sk_txt=sec.get('skills','')
    rest='\n'.join(v for k,v in sec.items() if k!='skills')
    in_rest=set(find_skills(rest)); in_sk=set(find_skills(sk_txt))
    skills={s:'applied' for s in in_rest}
    for s in in_sk-in_rest: skills[s]='listed'
    edu=sec.get('education','')
    dl=degree_levels(edu if edu.strip() else text)
    body='\n'.join(v for k,v in sec.items() if k not in('education','skills'))
    stated=[float(x) for x in YRS.findall(body) if float(x)<=50]
    iv=sorted((int(a),REF_YEAR if b.lower() in('present','current','now') else int(b)) for a,b in RNG.findall(body))
    tot=0; cs=ce=None
    for a,b in iv:
        if b<a: continue
        if cs is None: cs,ce=a,b
        elif a<=ce: ce=max(ce,b)
        else: tot+=ce-cs; cs,ce=a,b
    if cs is not None: tot+=ce-cs
    years=max(stated+[tot]) if (stated or iv) else None
    return dict(skills=skills,rest=rest,sk=sk_txt,years=years,deg=max(dl) if dl else None,words=len(text.split()),
                has_sk=bool(sk_txt.strip()),tok={'rest':_tok(rest),'sk':_tok(sk_txt)},grams={},text=text)
PREF=re.compile(r'(nice[- ]to[- ]have|good[- ]to[- ]have|preferred(?: skills)?|bonus|plus points?|desirable)\s*[:\-]',re.I)
REQ=re.compile(r'(requirements?|must[- ]have|required skills|mandatory|qualifications|what you.ll need|skills required)\s*[:\-]',re.I)
CUT=re.compile(r'\n\s*(responsibilities|benefits|about us|what we offer|how to apply|perks)\b',re.I)
CUE=re.compile(r'\b(plus|nice to have|familiarity|preferred|bonus|good to have|advantage|desirable)\b',re.I)
STOP={'years','year','experience','degree','bachelor','bachelors','master','masters','phd','graduate','communication','team','ability','work','role','about','looking','hiring','we','you','our','will','must','minimum','relevant','knowledge','skills','salary','location','freshers','welcome','or','equivalent','field'}
LEAD=re.compile(r'^(proficiency|experience|knowledge|expertise|familiarity|strong|good|hands-on|working|solid|excellent)\s+(?:(?:in|with|of|on)\s+)?',re.I)
def _items(zone):
    out=[]
    for chunk in re.split(r'\n|;|,|\.\s',zone):
        chunk=chunk.strip(' -•*\t.')
        if not chunk: continue
        sk=find_skills(chunk)
        if sk: out+=sk; continue
        for part in re.split(r'\s+and\s+',chunk):
            ph=LEAD.sub('',part.strip(' -•*.').lower()).strip()
            w=ph.split()
            if 1<=len(w)<=3 and not re.search(r'\d',ph) and not (set(w)&STOP) and re.fullmatch(r"[a-z0-9+#./ \-]+",ph): out.append(ph)
    return list(dict.fromkeys(out))
@functools.lru_cache(maxsize=None)
def parse_jd(text):
    m=PREF.search(text); mz=text[:m.start()] if m else text; pz=text[m.end():] if m else ''
    r=REQ.search(mz); structured=bool(r)
    if structured:
        zone=mz[r.end():]; c=CUT.search(zone); zone=zone[:c.start()] if c else zone
        pc=CUT.search(pz); pz=pz[:pc.start()] if pc else pz
        mand=_items(zone); pref=_items(pz)
    else:
        mand=[];pref=[]
        for s in re.split(r'(?<=[.!?])\s+|\n',text):
            (pref if CUE.search(s) else mand).extend(find_skills(s))
        mand=list(dict.fromkeys(mand)); pref=[p for p in dict.fromkeys(pref) if p not in mand]
    pref=[p for p in pref if p not in mand]
    ys=[float(x) for x in YRS.findall(text) if float(x)<=40]
    dl=degree_levels(text)
    return dict(mand=mand,pref=pref,years=min(ys) if ys else None,deg=min(dl) if dl else None,words=len(text.split()),structured=structured,
                allskills=find_skills(text))
def _fuzzy(r,R,part):
    n=len(r.split()); g=R['grams'].get((part,n))
    if g is None:
        t=R['tok'][part]; g=R['grams'][(part,n)]={' '.join(t[i:i+n]) for i in range(max(0,len(t)-n+1))}
    return any(abs(len(x)-len(r))<=2 and x[:1]==r[:1] and difflib.SequenceMatcher(None,x,r).ratio()>=0.88 for x in g)
def req_status(r,R):
    """applied | listed (skills-list only) | related (cluster mate) | absent"""
    if r in R['skills']: return R['skills'][r]
    if r not in ALLSET:
        p=re.compile(r'(?<![\w])'+r'[\s\-]+'.join(map(re.escape,r.split()))+r'(?![\w])',re.I)
        if p.search(R['rest']): return 'applied'
        if p.search(R['sk']): return 'listed'
    if len(r)>=5:
        if _fuzzy(r,R,'rest'): return 'applied'
        if _fuzzy(r,R,'sk'): return 'listed'
    if any(m in R['skills'] for m in CLUSTER_OF.get(r,[])): return 'related'
    return 'absent'
def _famvec(skills): return [len(set(skills)&set(v)) for v in FAMILIES.values()]
def _cos(a,b):
    na=sum(x*x for x in a)**.5; nb=sum(x*x for x in b)**.5
    return sum(x*y for x,y in zip(a,b))/(na*nb) if na and nb else 0.0
def compute(resume,jd):
    R=parse_resume(resume); J=parse_jd(jd); f={}; det={}
    def cov(reqs,pre):
        st={r:req_status(r,R) for r in reqs}; n=len(reqs); c=lambda k:sum(v==k for v in st.values())/n if n else 0.0
        f[pre+'_n']=n; f[pre+'_applied']=c('applied'); f[pre+'_listed']=c('listed'); f[pre+'_related']=c('related'); f[pre+'_absent']=c('absent') if n else 0.0
        f[pre+'_hard']=f[pre+'_applied']+f[pre+'_listed']; f[pre+'_soft']=f[pre+'_applied']+.5*f[pre+'_listed']+.4*f[pre+'_related']
        return st
    det['mand']=cov(J['mand'],'m'); det['pref']=cov(J['pref'],'p'); f['m_none']=int(not J['mand'])
    jy=J['years'] or 0; ry=R['years']
    f['jd_years']=jy; f['jd_years_missing']=int(J['years'] is None); f['res_years_missing']=int(ry is None); f['res_years']=ry or 0
    f['exp_ratio']=min((ry or 0)/jy,1.5) if jy else 1.0; f['exp_gap']=(ry or 0)-jy if ry is not None else 0
    f['res_deg']=R['deg'] or 0; f['jd_deg']=J['deg'] or 0; f['res_deg_missing']=int(R['deg'] is None); f['jd_deg_missing']=int(J['deg'] is None)
    f['deg_gap']=(R['deg']-J['deg']) if (R['deg'] and J['deg']) else 0
    jf=_famvec(J['allskills']); rf=_famvec(R['skills']); f['fam_cos']=_cos(jf,rf)
    f['fam_match']=int(bool(sum(jf)) and bool(sum(rf)) and jf.index(max(jf))==rf.index(max(rf)))
    ra=sum(v=='applied' for v in R['skills'].values()); rl=len(R['skills'])-ra
    f['res_n_skills']=len(R['skills']); f['res_n_applied']=ra; f['stuffing']=rl/(1+ra)
    f['res_words']=R['words']; f['has_skills_section']=int(R['has_sk'])
    A=set(R['skills']); B=set(J['allskills']); f['jaccard']=len(A&B)/len(A|B) if A|B else 0.0
    det['R']=R; det['J']=J
    return f,det
