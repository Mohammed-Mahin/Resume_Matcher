import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from model import predict
JD="Job Title: Senior Data Scientist\n\nRequirements:\n- Python\n- Machine Learning\n- SQL\n- Zorbflow\n- 4+ years of experience\n- Bachelor's degree\n\nNice to have:\n- Docker"
GOOD="Summary: Data Scientist with 6 years of experience.\n\nExperience:\nAcme - Data Scientist (2019 - Present)\n- Built models using Python and ML\n- Wrote SQL pipelines; deployed Zorbflow jobs\n\nEducation:\nB.Tech in Computer Science\n\nSkills: Python, SQL, Machine Learning, Docker"
BAD="Experience:\nShop - Sales Associate (2022 - 2024)\n- Handled customers and billing\n\nEducation:\nBachelor of Commerce\n\nSkills: Excel, Tally"
def test_outputs():
    for r in (predict(GOOD,JD),predict(BAD,JD)):
        json.dumps(r); assert 0<=r['score']<=100 and r['suitability'] in('Suitable','Partially Suitable','Unsuitable')
    assert predict(GOOD,JD)['score']>predict(BAD,JD)['score']
    assert 'zorbflow' in predict(GOOD,JD)['matched_skills']
def test_missing_info_is_not_mismatch():
    r=predict("Skills: Python, SQL, Machine Learning\n\nEducation:\nB.Tech",JD); assert r['experience_assessment']['status'].startswith('unknown')
def test_degenerate():
    r=predict("",""); json.dumps(r); assert r['warnings']
if __name__=='__main__':
    test_outputs(); test_missing_info_is_not_mismatch(); test_degenerate(); print(json.dumps(predict(GOOD,JD),indent=1)); print('all tests passed')
