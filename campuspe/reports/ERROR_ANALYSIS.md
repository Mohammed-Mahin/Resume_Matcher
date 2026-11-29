# Error analysis (HistGradientBoosting, held-out JDs)
Test pairs: 810; errors: 135 (16.7%); severe (U<->S) errors: 0.12%.

## Root-cause distribution
- near decision boundary (score noise): 69 (51%)
- injected label noise (flip): 26 (19%)
- other / extraction: 19 (14%)
- candidate experience missing (hidden info): 11 (8%)
- related-skill partial credit ambiguity: 8 (6%)
- listed-vs-applied evidence ambiguity: 2 (1%)

## Detailed cases (most confident wrong predictions)

### Case 76: true=Partial, predicted=Unsuitable (conf 0.98), family=data_science, profile=weak
- Cause: **injected label noise (flip)**
- Mandatory statuses: {'numpy': 'absent', 'sql': 'absent', 'python': 'absent', 'jupyter': 'absent', 'feature engineering': 'applied', 'computer vision': 'absent', 'machine learning': 'absent'}
- Candidate years=5 (JD needs 8.0); true score=0.27, true coverage=0.14
- JD: `We are hiring a Senior Applied Scientist. You will work with cross-functional teams to deliver high quality outcomes. Must have: numpy, sql, python, jupyter, feature engineering, computer vision, machine learning. 8+ years of expe...`
- Resume: `Summary: Applied Scientist focused on delivering reliable results. /  / Experience: / Company51 - Applied Scientist (2021 - 2025) / - Worked on features using Feature Engineering /  / Company6 - Applied Scientist (2020 - 2021) /  /  / Education: / B.Tech in Computer Science, XYZ ...`

### Case 71: true=Partial, predicted=Unsuitable (conf 0.97), family=data_science, profile=partial
- Cause: **injected label noise (flip)**
- Mandatory statuses: {'feature engineering': 'absent', 'computer vision': 'absent', 'jupyter': 'applied', 'pandas': 'absent', 'sql': 'absent', 'machine learning': 'absent'}
- Candidate years=7 (JD needs 8.0); true score=0.37, true coverage=0.17
- JD: `We are hiring a Senior Applied Scientist. You will work with cross-functional teams to deliver high quality outcomes. Must have: feature engineering, computer vision, jupyter, pandas, sql, machine learning. 8+ years of experience....`
- Resume: `Summary: Applied Scientist focused on delivering reliable results. /  / Experience: / Company32 - Applied Scientist (2019 - Present) / - Worked on features using Natural Language Processing / - Worked on features using jupyter / - Worked on pipelines using python /  / Educati...`

### Case 306: true=Partial, predicted=Suitable (conf 0.96), family=mobile, profile=strong
- Cause: **injected label noise (flip)**
- Mandatory statuses: {'firebase': 'listed', 'xcode': 'applied', 'dart': 'applied', 'java': 'applied', 'flutter': 'applied', 'git': 'applied'}
- Candidate years=3 (JD needs 2.0); true score=0.97, true coverage=1.00
- JD: `Job Title: App Developer /  / About the role: You will work with cross-functional teams to deliver high quality outcomes. /  / Requirements: / - firebase / - xcode / - dart / - java / - flutter / - git / - 2+ years of experience / - Bachelor's degree in ...`
- Resume: `Education: / B.Tech in Computer Science, XYZ University (2016 - 2020) /  / Skills: flutter | android | firebase | xcode | git | jetpack compose | swift | Dart | Kotln /  / Work Experience: / Company6 - App Developer (2023 - Present) / - Worked on pipelines using Rest Api / - ...`

### Case 742: true=Partial, predicted=Unsuitable (conf 0.95), family=hr, profile=good
- Cause: **near decision boundary (score noise)**
- Mandatory statuses: {'talent acquisition': 'absent', 'excel': 'absent', 'sourcing': 'absent', 'workday': 'listed', 'interviewing': 'applied', 'hris': 'absent'}
- Candidate years=None (JD needs 1.0); true score=0.51, true coverage=0.25
- JD: `We are looking for a Junior Talent Acquisition Specialist with strong experience in excel, sourcing, workday, interviewing, hris and talent acquisition. 1+ years of experience expected. B.Tech or equivalent bachelor degree. Famili...`
- Resume: `Experience: / Company75 - HR Executive / - Worked on delivery using Employee Engagement / - Worked on pipelines using Interviewing / - Worked on features using onboarding /  / Key Skills: Workday | Onboarding | Employee Engagement | interviewing...`

### Case 383: true=Partial, predicted=Suitable (conf 0.94), family=mobile, profile=strong
- Cause: **injected label noise (flip)**
- Mandatory statuses: {'sqlite': 'listed', 'swift': 'applied', 'dart': 'applied', 'java': 'applied', 'kotlin': 'listed', 'git': 'applied', 'xcode': 'applied'}
- Candidate years=1 (JD needs None); true score=0.78, true coverage=0.86
- JD: `We are looking for a Junior App Developer with strong experience in sqlite, swift, dart, java, kotlin, git and xcode. Freshers welcome expected. Bachelor's degree in a relevant field. Familiarity with jetpack compose, ios is a plu...`
- Resume: `Work Experience: / Company17 - Mobile Engineer (2024 - 2025) / - Worked on features using Git / - Worked on delivery using Dart / - Worked on campaigns using Swift / - Worked on delivery using Ios / - Worked on pipelines using Java / - Worked on features using xcode / - Worke...`

### Case 234: true=Partial, predicted=Suitable (conf 0.94), family=devops, profile=strong
- Cause: **near decision boundary (score noise)**
- Mandatory statuses: {'bash': 'applied', 'prometheus': 'applied', 'git': 'listed', 'docker': 'applied', 'ci/cd': 'applied', 'azure': 'listed'}
- Candidate years=3.0 (JD needs 1.0); true score=0.76, true coverage=0.83
- JD: `Job Title: Junior Site Reliability Engineer /  / About the role: Join a fast-growing team working on products used by thousands of customers. /  / Requirements: / - bash / - prometheus / - git / - docker / - ci/cd / - azure / - 1+ years of experience /  / ...`
- Resume: `Summary: Cloud Engineer with 3 years of experience focused on delivering reliable results. /  / Experience: / Company45 - Cloud Engineer / - Worked on reports using Docker / - Worked on features using aws / - Worked on pipelines using Bash /  / Company39 - Cloud Engineer / - Wo...`

### Case 650: true=Partial, predicted=Suitable (conf 0.94), family=finance, profile=strong
- Cause: **injected label noise (flip)**
- Mandatory statuses: {'bookkeeping': 'applied', 'gst': 'applied', 'taxation': 'applied', 'accounting': 'applied', 'sap': 'applied', 'valuation': 'applied'}
- Candidate years=2 (JD needs 2.0); true score=0.95, true coverage=1.00
- JD: `Job Title: Finance Manager /  / About the role: This is an opportunity to grow your career in a supportive environment. /  / Requirements: / - bookkeeping / - gst / - taxation / - accounting / - sap / - valuation / - 2+ years of experience / - B.Tech or ...`
- Resume: `Work Experience: / Company5 - Accountant (2025 - Present) / - Worked on delivery using txation / - Worked on pipelines using Gst / - Worked on campaigns using Bookkeeping / - Worked on campaigns using Auditing /  / Company34 - Accountant (2024 - 2025) / - Worked on campaigns ...`

### Case 502: true=Suitable, predicted=Partial (conf 0.93), family=qa, profile=weak
- Cause: **injected label noise (flip)**
- Mandatory statuses: {'jira': 'absent', 'python': 'absent', 'test planning': 'listed', 'manual testing': 'applied'}
- Candidate years=8.0 (JD needs 8.0); true score=0.62, true coverage=0.38
- JD: `We are hiring a Senior QA Engineer. This is an opportunity to grow your career in a supportive environment. Must have: jira, python, test planning, manual testing. 8+ years of experience. Good to have: bug tracking, java....`
- Resume: `Summary: QA Engineer with 8 years of experience focused on delivering reliable results. / Professional Experience: / Company86 - QA Engineer / - Worked on delivery using java / - Worked on campaigns using selenium /  / Company76 - QA Engineer / - Worked on features using bu...`

## Performance across profiles and job categories
- family / backend: n=72, macro_f1=0.83, acc=0.82
- family / data_engineering: n=81, macro_f1=0.87, acc=0.88
- family / data_science: n=81, macro_f1=0.80, acc=0.79
- family / devops: n=72, macro_f1=0.88, acc=0.89
- family / finance: n=90, macro_f1=0.83, acc=0.84
- family / frontend: n=45, macro_f1=0.83, acc=0.84
- family / hr: n=99, macro_f1=0.81, acc=0.82
- family / marketing: n=63, macro_f1=0.85, acc=0.84
- family / mobile: n=117, macro_f1=0.84, acc=0.84
- family / qa: n=90, macro_f1=0.79, acc=0.79
- profile / good: n=178, macro_f1=0.59, acc=0.73
- profile / offrole: n=104, macro_f1=0.50, acc=0.99
- profile / partial: n=190, macro_f1=0.70, acc=0.81
- profile / strong: n=144, macro_f1=0.51, acc=0.86
- profile / stuffed: n=70, macro_f1=0.88, acc=0.90
- profile / weak: n=124, macro_f1=0.75, acc=0.82
- experience_missing / 0: n=560, acc=0.84
- experience_missing / 1: n=250, acc=0.82
- jd_format / A list: n=252, acc=0.83
- jd_format / B inline: n=207, acc=0.84
- jd_format / C prose: n=351, acc=0.83