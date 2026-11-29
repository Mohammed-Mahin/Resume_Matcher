"""Synthetic dataset generator. Ground truth comes from a HIDDEN latent state of the candidate (true proficiency per skill,
true years, true degree) + Gaussian noise + 4% label flips. The latent state is rendered into messy free text; features are
extracted from the TEXT only (never from the latent state), so the model must recover it from unstructured input."""
import random, re
import pandas as pd
from taxonomy import *
FILL=["Join a fast-growing team working on products used by thousands of customers.","We value ownership, collaboration and continuous learning.",
 "You will work with cross-functional teams to deliver high quality outcomes.","This is an opportunity to grow your career in a supportive environment."]
DEGW={2:["Bachelor's degree in a relevant field","B.Tech or equivalent bachelor degree","Bachelor's degree in Computer Science or related field"],3:["Master's degree in a relevant field","M.Tech or MBA preferred background"]}
DEGR={1:['Diploma in Engineering'],2:['B.Tech in Computer Science','Bachelor of Science','BCA','Bachelor of Commerce'],3:['M.Tech','MBA','Master of Science'],4:['PhD']}
PRE=['zorb','quan','velo','nex','krypt','lumi','vorta','axi','pyro','helio']; SUF=['flow','tix','db','forge','sync','kit','graph','lytics']
def fake_skill(rng): return rng.choice(PRE)+rng.choice(SUF)
def gen_jd(rng,jid,fam,oov=False):
    pool=FAMILIES[fam][:]; rng.shuffle(pool); k=rng.randint(4,7); mand=pool[:k]; pref=pool[k:k+rng.randint(2,3)]
    if oov:
        n=rng.randint(2,3); mand=mand[:k-n]+list(dict.fromkeys(fake_skill(rng) for _ in range(n)))
        pref=pref[:-1]+[fake_skill(rng)]
    lvl=rng.choice(['Junior','Mid','Senior']); yrs={'Junior':rng.randint(0,2),'Mid':rng.randint(2,4),'Senior':rng.randint(5,8)}[lvl]
    deg=rng.choice([0,2,2,2,3]); title=(lvl+' ' if lvl!='Mid' else '')+rng.choice(TITLES[fam])
    ytxt=f"{yrs}+ years of experience" if yrs else "Freshers welcome"; dtxt=rng.choice(DEGW[deg]) if deg else None
    fmt=rng.choice(['A','B']) if oov else rng.choice(['A','B','C','C'])
    if fmt=='A':
        lines=[f"Job Title: {title}","",f"About the role: {rng.choice(FILL)}","","Requirements:"]+[f"- {s}" for s in mand]+[f"- {ytxt}"]
        if dtxt: lines.append(f"- {dtxt}")
        if pref: lines+=["","Nice to have:"]+[f"- {s}" for s in pref]
        txt="\n".join(lines)
    elif fmt=='B':
        txt=f"We are hiring a {title}. {rng.choice(FILL)} Must have: {', '.join(mand)}. {ytxt}. "+(f"{dtxt}. " if dtxt else "")+(f"Good to have: {', '.join(pref)}." if pref else "")
    else:
        txt=f"We are looking for a {title} with strong experience in {', '.join(mand[:-1])} and {mand[-1]}. {ytxt} expected. "+(f"{dtxt}. " if dtxt else "")+(f"Familiarity with {', '.join(pref)} is a plus." if pref else "")
    return dict(jid=jid,fam=fam,mand=mand,pref=pref,years=yrs,deg=deg,text=txt,title=title)
def prof(s,cand):
    v=cand.get(s)
    if v=='applied': return 1.0
    if v=='listed': return .5
    return .4 if any(m in cand for m in CLUSTER_OF.get(s,[])) else 0.0
def gen_resume(rng,jd,profile):
    fam=jd['fam']; cand={}; cov={'strong':(.9,1),'good':(.7,.9),'partial':(.35,.65),'weak':(0,.3),'offrole':(0,0),'stuffed':(.8,1)}[profile]
    if profile=='offrole':
        f2=rng.choice([f for f in FAMILIES if f!=fam]); fam_r=f2
        for s in rng.sample(FAMILIES[f2],rng.randint(6,10)): cand[s]=rng.choice(['applied','applied','listed'])
    else:
        fam_r=fam; p=rng.uniform(*cov)
        for s in jd['mand']:
            if rng.random()<p: cand[s]='listed' if profile=='stuffed' else ('applied' if rng.random()<.8 else 'listed')
        for s in jd['pref']:
            if rng.random()<(.7 if profile=='strong' else .35): cand[s]='listed' if profile=='stuffed' else 'applied'
        for s in rng.sample(FAMILIES[fam],rng.randint(2,5)):
            cand.setdefault(s,'listed' if profile=='stuffed' else rng.choice(['applied','listed']))
    req=jd['years']
    y={'strong':req+rng.randint(0,3),'good':req+rng.randint(-1,2),'partial':req-rng.randint(1,3),'weak':rng.randint(0,max(1,req)),'offrole':rng.randint(1,8),'stuffed':rng.choice([0,0,1])}[profile]
    y=max(0,y); deg=2 if profile=='stuffed' else rng.choice([1,2,2,2,3,3,4])
    cm=sum(prof(s,cand) for s in jd['mand'])/len(jd['mand']); cp=sum(prof(s,cand) for s in jd['pref'])/len(jd['pref']) if jd['pref'] else 0
    et=1 if req==0 else min(y/req,1); dt=1 if (jd['deg']==0 or deg>=jd['deg']) else (.5 if deg==jd['deg']-1 else .2)
    sc=.6*cm+.1*cp+.2*et+.1*dt+rng.gauss(0,.06)
    lab=2 if (sc>=.78 and cm>=.7) else 0 if (sc<.5 or cm<.25) else 1; flipped=0
    if rng.random()<.04:
        n=max(0,min(2,lab+rng.choice([-1,1])))
        if n!=lab: lab=n; flipped=1
    def mention(s):
        a=rng.choice(ALIASES[s]) if s in ALIASES and rng.random()<.25 else s
        if len(a)>=6 and rng.random()<.03: i=rng.randint(1,len(a)-2); a=a[:i]+a[i+1:]
        return a.title() if rng.random()<.5 else a
    title=rng.choice(TITLES[fam_r]); style=rng.choices(['stated','ranges','both','none'],[.35,.35,.2,.1])[0]
    parts=[]; ap=[s for s,v in cand.items() if v=='applied']; rng.shuffle(ap)
    if rng.random()<.6 or style in('stated','both'):
        parts.append(f"Summary: {title} "+(f"with {y} years of experience " if style in('stated','both') and y else "")+"focused on delivering reliable results.")
    if y==0:
        parts.append("Projects:\n"+"\n".join(f"- Built a project using {mention(s)} and teamwork" for s in ap[:4]))
    else:
        jobs=[];left=y;end=REF=2026
        while left>0 and len(jobs)<3:
            d=left if (len(jobs)==2 or rng.random()<.5) else rng.randint(1,left); jobs.append(d); left-=d
        ex=[];end=2026-rng.randint(0,1); chunks=[ap[i::len(jobs)] for i in range(len(jobs))]
        for j,d in enumerate(jobs):
            dates=f" ({end-d} - {'Present' if j==0 and end==2026 else end})" if style in('ranges','both') else ""
            ex.append(f"Company{rng.randint(1,99)} - {title}{dates}\n"+"\n".join(f"- Worked on {rng.choice(['delivery','features','pipelines','campaigns','reports'])} using {mention(s)}" for s in chunks[j]))
            end-=d
        parts.append(rng.choice(['Experience','Work Experience','Professional Experience'])+":\n"+"\n\n".join(ex))
    if rng.random()<.85: parts.append("Education:\n"+f"{rng.choice(DEGR[deg])}, XYZ University (2016 - 2020)")
    lst=[s for s,v in cand.items() if v=='listed' or rng.random()<.8]; rng.shuffle(lst)
    if lst: parts.append(rng.choice(['Skills','Technical Skills','Key Skills'])+": "+rng.choice([", "," | "]).join(mention(s) for s in lst))
    if rng.random()<.3: rng.shuffle(parts)
    return dict(text=("\n\n" if rng.random()<.7 else "\n").join(parts),label=lab,flipped=flipped,true_score=sc,true_cov=cm,true_years=y,true_deg=deg)
def build(seed=42,n_jd=36,per_jd=9,oov=False):
    rng=random.Random(seed+(1000 if oov else 0)); rows=[]; jid=0
    for fam in FAMILIES:
        for _ in range(n_jd):
            jd=gen_jd(rng,f"{'O' if oov else 'J'}{jid}",fam,oov); jid+=1
            for _ in range(per_jd):
                pr=rng.choices(['strong','good','partial','weak','offrole','stuffed'],[.18,.22,.22,.15,.13,.10])[0]
                r=gen_resume(rng,jd,pr); rows.append(dict(jd_id=jd['jid'],family=fam,profile=pr,resume=r['text'],jd=jd['text'],**{k:r[k] for k in('label','flipped','true_score','true_cov','true_years','true_deg')}))
    return pd.DataFrame(rows)
if __name__=='__main__':
    d=build(); print(d.shape,d.label.value_counts().to_dict()); r=d.iloc[0]; print(r.jd,'\n---\n',r.resume,'\n',r.label)
