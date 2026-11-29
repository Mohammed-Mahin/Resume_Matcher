"""Skill taxonomy: 10 role families, aliases, and 'related skill' clusters (partial transfer)."""
import re
FAMILIES = {
 'data_science': ['python','machine learning','deep learning','pytorch','tensorflow','scikit-learn','pandas','numpy','nlp','statistics','sql','feature engineering','computer vision','jupyter'],
 'backend': ['java','spring boot','python','django','flask','node.js','rest api','sql','postgresql','mongodb','redis','microservices','docker','git'],
 'frontend': ['javascript','typescript','react','angular','vue','html','css','redux','webpack','jest','responsive design','figma','next.js','git'],
 'devops': ['docker','kubernetes','aws','terraform','jenkins','ci/cd','linux','ansible','bash','prometheus','grafana','azure','git','python'],
 'mobile': ['kotlin','swift','android','ios','flutter','react native','dart','firebase','rest api','xcode','java','git','jetpack compose','sqlite'],
 'data_engineering': ['python','sql','spark','hadoop','kafka','airflow','etl','snowflake','aws','data warehousing','scala','hive','dbt','postgresql'],
 'qa': ['selenium','test automation','manual testing','pytest','junit','jira','postman','cypress','api testing','sql','python','java','test planning','bug tracking'],
 'marketing': ['seo','content marketing','google analytics','social media marketing','email marketing','copywriting','google ads','hubspot','market research','brand management','canva','a/b testing','excel','crm'],
 'finance': ['financial modeling','accounting','excel','tally','gst','budgeting','forecasting','auditing','sap','financial reporting','taxation','bookkeeping','quickbooks','valuation'],
 'hr': ['recruitment','talent acquisition','onboarding','payroll','employee engagement','hris','performance management','labor law','sourcing','interviewing','workday','compensation','training and development','excel'],
}
TITLES = {'data_science':['Data Scientist','AI Engineer','Applied Scientist'],'backend':['Backend Developer','Software Engineer','Server Side Engineer'],
 'frontend':['Frontend Developer','UI Engineer','Web Developer'],'devops':['DevOps Engineer','Site Reliability Engineer','Cloud Engineer'],
 'mobile':['Mobile App Developer','Mobile Engineer','App Developer'],'data_engineering':['Data Engineer','Analytics Engineer','Big Data Engineer'],
 'qa':['QA Engineer','Test Engineer','SDET'],'marketing':['Digital Marketing Executive','Marketing Manager','Growth Marketer'],
 'finance':['Accountant','Financial Analyst','Finance Manager'],'hr':['HR Executive','Talent Acquisition Specialist','HR Business Partner']}
ALIASES = {'javascript':['js'],'machine learning':['ml'],'postgresql':['postgres'],'kubernetes':['k8s'],'scikit-learn':['sklearn','scikit learn'],
 'node.js':['nodejs','node js'],'nlp':['natural language processing'],'ci/cd':['cicd','ci cd'],'react':['reactjs','react.js'],'aws':['amazon web services'],
 'rest api':['restful api','rest apis','restful apis'],'mongodb':['mongo'],'seo':['search engine optimization'],'a/b testing':['ab testing'],
 'excel':['ms excel','microsoft excel'],'test automation':['automation testing'],'git':['github'],'google analytics':['ga4'],'deep learning':['neural networks'],
 'tensorflow':['tf'],'html':['html5'],'css':['css3']}
CLUSTERS = [{'pytorch','tensorflow'},{'react','angular','vue','next.js'},{'aws','azure'},{'selenium','cypress'},{'spark','hadoop','hive'},
 {'postgresql','mongodb','sqlite','redis'},{'django','flask','spring boot','node.js'},{'kotlin','swift','dart'},{'tally','quickbooks','sap'},
 {'google ads','social media marketing','email marketing'},{'recruitment','talent acquisition','sourcing'},{'junit','pytest'},{'terraform','ansible'},{'airflow','dbt'}]
CLUSTER_OF = {s:[m for m in c if m!=s] for c in CLUSTERS for s in c}
ALLSET = {s for v in FAMILIES.values() for s in v}
PATS = {s:[re.compile(r'(?<![\w+#.])'+re.escape(a)+r'(?![\w+#])',re.I) for a in [s]+ALIASES.get(s,[])] for s in ALLSET}
def find_skills(text):
    """Canonical taxonomy skills in text, ordered by first appearance."""
    hits=[]
    for s,ps in PATS.items():
        pos=[m.start() for p in ps for m in [p.search(text)] if m]
        if pos: hits.append((min(pos),s))
    return [s for _,s in sorted(hits)]
