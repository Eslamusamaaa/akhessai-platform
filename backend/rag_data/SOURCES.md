# Corpus sources

The RAG corpus has **500 documents**: 120 legacy documents from the first version (written before per-document sourcing; `legacy: true`) and **380 sourced documents**, each written as original Arabic text from one public page read live on its `accessed_at` date. No source text is copied; every number and claim in a sourced document comes from the page in its `source_url`.

This file is generated from `documents/corpus.jsonl` and lists every source page with the number of documents written from it. Licence notes are copied from each record's `license` field.

## By website

| Website | Documents | Share of corpus |
|---|---:|---:|
| asha.org | 41 | 8.2% |
| aacap.org | 36 | 7.2% |
| cdc.gov | 35 | 7.0% |
| childmind.org | 34 | 6.8% |
| nhs.uk | 33 | 6.6% |
| kidshealth.org | 31 | 6.2% |
| understood.org | 30 | 6.0% |
| nimh.nih.gov | 28 | 5.6% |
| help-for-early-years-providers.education.gov.uk | 20 | 4.0% |
| nichd.nih.gov | 18 | 3.6% |
| berkshirehealthcare.nhs.uk | 15 | 3.0% |
| healthychildren.org | 14 | 2.8% |
| nidcd.nih.gov | 10 | 2.0% |
| who.int | 5 | 1.0% |
| autism.org.uk | 5 | 1.0% |
| developingchild.harvard.edu | 4 | 0.8% |
| moh.gov.sa | 3 | 0.6% |
| somersetft.nhs.uk | 3 | 0.6% |
| sensoryhealth.org | 3 | 0.6% |
| gatesheadhealth.nhs.uk | 2 | 0.4% |
| bury.gov.uk | 2 | 0.4% |
| nice.org.uk | 2 | 0.4% |
| swbh.nhs.uk | 1 | 0.2% |
| nhsforthvalley.com | 1 | 0.2% |
| dbth.nhs.uk | 1 | 0.2% |
| healthforunder5s.co.uk | 1 | 0.2% |
| leicspart.nhs.uk | 1 | 0.2% |
| royalwolverhampton.nhs.uk | 1 | 0.2% |
| *(legacy, no per-document source)* | 120 | 24.0% |

No website supplies more than 15% of the corpus (`validate_corpus.py` enforces the cap).

## Every source page

### AACAP Facts for Families (36 documents)

Licence: © American Academy of Child and Adolescent Psychiatry — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Fighting and Biting](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/Fighting-And-Biting-081.aspx) | 3 |
| [ADHD](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/ADHD-006.aspx) | 2 |
| [Bullying](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/Bullying-080.aspx) | 2 |
| [Children With Learning Disorders](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/Children-With-Learning-Disorders-016.aspx) | 2 |
| [Children With Oppositional Defiant Disorder](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/Children-With-Oppositional-Defiant-Disorder-072.aspx) | 2 |
| [Conduct Disorder](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/Conduct-Disorder-033.aspx) | 2 |
| [Disruptive Mood Dysregulation Disorder (DMDD)](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/Disruptive-Mood-Dysregulation-Disorder-_DMDD_-110.aspx) | 2 |
| [Panic Disorder in Children and Adolescents](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/Panic-Disorder-In-Children-And-Adolescents-050.aspx) | 2 |
| [Physical Symptoms of Emotional Distress: Somatic Symptoms and Related Disorders](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/Physical_Symptoms_of_Emotional_Distress-Somatic_Symptoms_and_Related_Disorders-124.aspx) | 2 |
| [Posttraumatic Stress Disorder (PTSD)](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/Posttraumatic-Stress-Disorder-PTSD-070.aspx) | 2 |
| [School Refusal](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/School-Refusal-007.aspx) | 2 |
| [Temper Tantrums](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/Temper_Tantrums.aspx) | 2 |
| [The Depressed Child](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/The-Depressed-Child-004.aspx) | 2 |
| [When to Seek Help for Your Child](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/When-To-Seek-Help-For-Your-Child-024.aspx) | 2 |
| [Discipline](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/Discipline-043.aspx) | 1 |
| [Hair Pulling (Trichotillomania)](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/Hair-Pulling-_Trichotillomania_-096.aspx) | 1 |
| [Physical Punishment](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/Physical-Punishment-105.aspx) | 1 |
| [Services in School for Children with Special Needs: What Parents Need to Know](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/Services-In-School-For-Children-With-Special-Needs-What-Parents-Need-To-Know-083.aspx) | 1 |
| [Starting School](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/Starting-School-082.aspx) | 1 |
| [The Anxious Child](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/The-Anxious-Child-047.aspx) | 1 |
| [The Child With Autism](https://www.aacap.org/AACAP/Families_and_Youth/Facts_for_Families/FFF-Guide/The-Child-With-Autism-011.aspx) | 1 |

### CDC (35 documents)

Licence: Public domain (U.S. CDC) — original Arabic text with attribution; US public domain (CDC) — adapted and translated with attribution

| Page | Docs |
|---|---:|
| [Behavior Therapy for Young Children with ADHD](https://www.cdc.gov/adhd/treatment/behavior-therapy.html) | 5 |
| [Learn the Signs. Act Early. Milestones](https://www.cdc.gov/act-early/milestones/index.html) | 4 |
| [ADHD in the Classroom](https://www.cdc.gov/adhd/treatment/classroom.html) | 4 |
| [Milestones by 3 Years](https://www.cdc.gov/act-early/milestones/3-years.html) | 3 |
| [Symptoms of ADHD](https://www.cdc.gov/adhd/signs-symptoms/index.html) | 3 |
| [About Bullying (Youth Violence Prevention)](https://www.cdc.gov/youth-violence/about/about-bullying.html) | 3 |
| [Milestones by 18 Months](https://www.cdc.gov/act-early/milestones/18-months.html) | 2 |
| [Milestones by 4 Years](https://www.cdc.gov/act-early/milestones/4-years.html) | 2 |
| [Signs and Symptoms of Autism Spectrum Disorder](https://www.cdc.gov/autism/signs-symptoms/index.html) | 2 |
| [Positive Parenting Tips: Preschoolers (3-5 years)](https://www.cdc.gov/child-development/positive-parenting-tips/preschooler-3-5-years.html) | 2 |
| [About Anxiety and Depression in Children](https://www.cdc.gov/children-mental-health/about/about-anxiety-and-depression-in-children.html) | 2 |
| [About Behavior or Conduct Problems in Children](https://www.cdc.gov/children-mental-health/about/about-behavior-or-conduct-problems-in-children.html) | 2 |
| [Milestones by 2 Years](https://www.cdc.gov/act-early/milestones/2-years.html) | 1 |

### Child Mind Institute (34 documents)

Licence: © Child Mind Institute — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Sensory Processing Issues Explained](https://childmind.org/article/sensory-processing-issues-explained/) | 3 |
| [ADHD: A Parent's Guide](https://childmind.org/guide/parents-guide-to-adhd/) | 3 |
| [Dyscalculia: A Quick Guide](https://childmind.org/guide/quick-guide-to-dyscalculia/) | 3 |
| [Language Disorder in Children: A Quick Guide](https://childmind.org/guide/quick-guide-to-language-disorder/) | 3 |
| [Oppositional Defiant Disorder: A Quick Guide](https://childmind.org/guide/quick-guide-to-oppositional-defiant-disorder/) | 3 |
| [Separation Anxiety Disorder: A Quick Guide](https://childmind.org/guide/quick-guide-to-separation-anxiety-disorder/) | 3 |
| [Speech Sound Disorder: A Quick Guide](https://childmind.org/guide/quick-guide-to-speech-sound-disorder/) | 3 |
| [How Can We Help Kids With Nonverbal Learning Disorder?](https://childmind.org/article/how-can-we-help-kids-with-non-verbal-learning-disorder/) | 2 |
| [Dysgraphia: A Quick Guide](https://childmind.org/guide/quick-guide-to-dysgraphia/) | 2 |
| [Obsessive-Compulsive Disorder: A Quick Guide](https://childmind.org/guide/quick-guide-to-obsessive-compulsive-disorder/) | 2 |
| [Social Anxiety Disorder: A Quick Guide](https://childmind.org/guide/quick-guide-to-social-anxiety-disorder/) | 2 |
| [Teacher's Guide to ADHD in the Classroom](https://childmind.org/guide/teachers-guide-to-adhd-in-the-classroom/) | 2 |
| [Teacher's Guide to Anxiety in the Classroom](https://childmind.org/guide/teachers-guide-to-anxiety-in-the-classroom/) | 2 |
| [Strategies for Helping Kids With Auditory Processing Disorder](https://childmind.org/article/help-for-kids-with-auditory-processing-disorder/) | 1 |

### ASHA Practice Portal (33 documents)

Licence: © ASHA — used as evidence base only; original Arabic text with attribution; © American Speech-Language-Hearing Association (ASHA) — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Spoken Language Disorders](https://www.asha.org/practice-portal/clinical-topics/spoken-language-disorders/) | 11 |
| [Speech Sound Disorders: Articulation and Phonology](https://www.asha.org/practice-portal/clinical-topics/articulation-and-phonology/) | 6 |
| [Fluency Disorders](https://www.asha.org/practice-portal/clinical-topics/fluency-disorders/) | 6 |
| [Childhood Apraxia of Speech](https://www.asha.org/practice-portal/clinical-topics/childhood-apraxia-of-speech/) | 4 |
| [Late Language Emergence](https://www.asha.org/practice-portal/clinical-topics/late-language-emergence/) | 2 |
| [Autism](https://www.asha.org/practice-portal/clinical-topics/autism/) | 1 |
| [Selective Mutism](https://www.asha.org/practice-portal/clinical-topics/selective-mutism/) | 1 |
| [Social Communication Disorder](https://www.asha.org/practice-portal/clinical-topics/social-communication-disorder/) | 1 |
| [Written Language Disorders](https://www.asha.org/practice-portal/clinical-topics/written-language-disorders/) | 1 |

### NHS (33 documents)

Licence: NHS website (nhs.uk) content — used as evidence base; original Arabic text with attribution; © Crown copyright (NHS website), Open Government Licence v3.0 — original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Signs of autism in children](https://www.nhs.uk/conditions/autism/signs/children/) | 5 |
| [Anxiety in children (advice for parents)](https://www.nhs.uk/mental-health/children-and-young-adults/advice-for-parents/anxiety-in-children/) | 5 |
| [Selective mutism](https://www.nhs.uk/mental-health/conditions/selective-mutism/) | 5 |
| [Dyslexia](https://www.nhs.uk/conditions/dyslexia/) | 4 |
| [Temper tantrums](https://www.nhs.uk/baby/babys-development/behaviour/temper-tantrums/) | 3 |
| [ADHD in children and young people: living with](https://www.nhs.uk/conditions/attention-deficit-hyperactivity-disorder-adhd/living-with/) | 3 |
| [ADHD in children and young people](https://www.nhs.uk/conditions/attention-deficit-hyperactivity-disorder-adhd/symptoms/) | 3 |
| [Autism: help with behaviour](https://www.nhs.uk/conditions/autism/autism-and-everyday-life/help-with-behaviour/) | 3 |
| [Help your baby learn to talk](https://www.nhs.uk/baby/babys-development/play-and-learning/help-your-baby-learn-to-talk/) | 2 |

### KidsHealth (31 documents)

Licence: © The Nemours Foundation (KidsHealth) — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Delayed Speech or Language Development](https://kidshealth.org/en/parents/not-talk.html) | 2 |
| [Separation Anxiety](https://kidshealth.org/en/parents/sep-anxiety.html) | 2 |
| [Speech and Language Disorders Factsheet (for Schools)](https://kidshealth.org/en/parents/speech-language-factsheet.html) | 2 |
| [504 Education Plans](https://kidshealth.org/en/parents/504-teachers.html) | 1 |
| [ADHD Factsheet (for Schools)](https://kidshealth.org/en/parents/adhd-factsheet.html) | 1 |
| [ADHD and School](https://kidshealth.org/en/parents/adhd-school.html) | 1 |
| [Therapy for ADHD](https://kidshealth.org/en/parents/adhd-therapy.html) | 1 |
| [Autism Factsheet (for Schools)](https://kidshealth.org/en/parents/autism-factsheet.html) | 1 |
| [9 Ways to Boost Your Child's Self-Esteem](https://kidshealth.org/en/parents/boost-self-esteem.html) | 1 |
| [Helping Kids Get Organized](https://kidshealth.org/en/parents/child-organized.html) | 1 |
| [Communication and Your 2- to 3-Year-Old](https://kidshealth.org/en/parents/comm-2-to-3.html) | 1 |
| [Communication and Your 4- to 5-Year-Old](https://kidshealth.org/en/parents/comm-4-to-5.html) | 1 |
| [Depression Factsheet (for Schools)](https://kidshealth.org/en/parents/depression-factsheet.html) | 1 |
| [Dyslexia](https://kidshealth.org/en/parents/dyslexia.html) | 1 |
| [Hearing Evaluation in Children](https://kidshealth.org/en/parents/hear.html) | 1 |
| [Individualized Education Programs (IEPs) (for Teachers)](https://kidshealth.org/en/parents/iep-teachers.html) | 1 |
| [Language Disorders Factsheet (for Schools)](https://kidshealth.org/en/parents/language-factsheet.html) | 1 |
| [OCD Factsheet (for Schools)](https://kidshealth.org/en/parents/ocd-factsheet.html) | 1 |
| [Oppositional Defiant Disorder Factsheet (for Schools)](https://kidshealth.org/en/parents/odd-factsheet.html) | 1 |
| [Parenting a Child With ADHD](https://kidshealth.org/en/parents/parenting-kid-adhd.html) | 1 |
| [The Magic Years: Imaginative Play](https://kidshealth.org/en/parents/play-magic.html) | 1 |
| [Reading to Your Toddler](https://kidshealth.org/en/parents/reading-toddler.html) | 1 |
| [Teaching Your Child Self-Control](https://kidshealth.org/en/parents/self-control.html) | 1 |
| [Social Anxiety Factsheet (for Schools)](https://kidshealth.org/en/parents/social-phobia-factsheet.html) | 1 |
| [Toddlers: Biting](https://kidshealth.org/en/parents/stop-biting.html) | 1 |
| [Stress in Childhood](https://kidshealth.org/en/parents/stress.html) | 1 |
| [Taming Tempers](https://kidshealth.org/en/parents/temper.html) | 1 |
| [Helping Kids Heal After Trauma](https://kidshealth.org/en/parents/trauma-care.html) | 1 |

### Understood.org (30 documents)

Licence: © Understood.org — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [8 fun games that can improve executive function skills](https://www.understood.org/en/articles/8-fun-games-that-can-improve-your-childs-executive-functioning-skills) | 1 |
| [ADHD discipline strategies](https://www.understood.org/en/articles/adhd-discipline-strategies) | 1 |
| [ADHD or immaturity? What the research really means for parents](https://www.understood.org/en/articles/adhd-or-immaturity-what-the-research-really-means-for-parents) | 1 |
| [ADHD outbursts: how to respond to your child](https://www.understood.org/en/articles/adhd-outburst-how-to-respond-to-your-child) | 1 |
| [8 ADHD teaching strategies](https://www.understood.org/en/articles/adhd-teaching-strategies) | 1 |
| [ADHD: what you're seeing in your preschooler](https://www.understood.org/en/articles/adhd-what-youre-seeing-in-your-preschooler) | 1 |
| [Can toddlers have ADHD?](https://www.understood.org/en/articles/can-toddlers-have-adhd) | 1 |
| [Why is my child having trouble focusing?](https://www.understood.org/en/articles/child-trouble-focusing) | 1 |
| [Classroom accommodations for executive function challenges](https://www.understood.org/en/articles/classroom-accommodations-executive-function-challenges) | 1 |
| [Classroom accommodations for ADHD](https://www.understood.org/en/articles/classroom-accommodations-for-adhd) | 1 |
| [Classroom accommodations for language disorders](https://www.understood.org/en/articles/classroom-accommodations-for-language-disorders) | 1 |
| [Classroom accommodations for sensory processing challenges](https://www.understood.org/en/articles/classroom-accommodations-for-sensory-processing-challenges) | 1 |
| [Why classroom behavior charts might not work for students with ADHD](https://www.understood.org/en/articles/classroom-behavior-management-system-adhd) | 1 |
| [Dyscalculia in preschool: 4 signs you might see](https://www.understood.org/en/articles/dyscalculia-in-preschool-4-signs-you-might-see) | 1 |
| [Dyslexia in preschool: 4 signs you might see](https://www.understood.org/en/articles/dyslexia-in-preschool-4-signs-you-might-see) | 1 |
| [Fidgets for kids with ADHD](https://www.understood.org/en/articles/fidgets-for-kids-with-adhd) | 1 |
| [Trouble with flexible thinking](https://www.understood.org/en/articles/flexible-thinking-what-you-need-to-know) | 1 |
| [How executive function challenges can impact reading](https://www.understood.org/en/articles/how-executive-function-challenges-can-impact-reading) | 1 |
| [Is my preschooler overly distractible?](https://www.understood.org/en/articles/is-my-preschooler-overly-distractible-how-can-i-tell) | 1 |
| [Self-control: what it means for kids](https://www.understood.org/en/articles/self-control-what-it-means-for-kids) | 1 |
| [Tests for executive function challenges](https://www.understood.org/en/articles/tests-for-executive-functioning-issues) | 1 |
| [Trouble with expressive language: what you're seeing](https://www.understood.org/en/articles/trouble-with-expressive-language-what-youre-seeing) | 1 |
| [Trouble with receptive language: what you're seeing](https://www.understood.org/en/articles/trouble-with-receptive-language-what-youre-seeing) | 1 |
| [Understanding hyperactivity](https://www.understood.org/en/articles/understanding-hyperactivity) | 1 |
| [Understanding impulsivity](https://www.understood.org/en/articles/understanding-impulsivity) | 1 |
| [Understanding your child's trouble with listening comprehension](https://www.understood.org/en/articles/understanding-your-childs-trouble-with-listening-comprehension) | 1 |
| [Ways executive function challenges can impact math](https://www.understood.org/en/articles/ways-executive-functioning-challenges-can-impact-math) | 1 |
| [What is sensory overload?](https://www.understood.org/en/articles/what-is-sensory-overload) | 1 |
| [7 signs a student needs explicit reading instruction](https://www.understood.org/en/articles/what-ive-seen-7-signs-a-student-needs-explicit-reading-instruction) | 1 |
| [Working memory: what it is and how it works](https://www.understood.org/en/articles/working-memory-what-it-is-and-how-it-works) | 1 |

### NIMH (NIH) (28 documents)

Licence: US government work (NIH) — adapted and translated with attribution; US government work (NIMH) — adapted with attribution; US public domain (NIMH; text reusable with citation, images excluded) — adapted with attribution

| Page | Docs |
|---|---:|
| [ADHD in Children and Teens: What You Need to Know](https://www.nimh.nih.gov/health/publications/attention-deficit-hyperactivity-disorder-in-children-and-teens-what-you-need-to-know) | 6 |
| [Autism Spectrum Disorder (publication)](https://www.nimh.nih.gov/health/publications/autism-spectrum-disorder) | 6 |
| [Children and Mental Health](https://www.nimh.nih.gov/health/topics/child-and-adolescent-mental-health) | 5 |
| [Teen Depression: More Than Just Moodiness](https://www.nimh.nih.gov/health/publications/teen-depression) | 3 |
| [Warning Signs of Suicide](https://www.nimh.nih.gov/health/publications/warning-signs-of-suicide) | 3 |
| [Attention-Deficit/Hyperactivity Disorder](https://www.nimh.nih.gov/health/topics/attention-deficit-hyperactivity-disorder-adhd) | 3 |
| [Anxiety Disorders](https://www.nimh.nih.gov/health/topics/anxiety-disorders) | 1 |
| [Suicide Prevention](https://www.nimh.nih.gov/health/topics/suicide-prevention) | 1 |

### UK Department for Education (20 documents)

Licence: Contains public sector information licensed under the Open Government Licence v3.0 (UK Department for Education, Help for early years providers) — original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Help for early years providers: Exploring language](https://help-for-early-years-providers.education.gov.uk/areas-of-learning/communication-and-language/exploring-language) | 1 |
| [Help for early years providers: Interactions](https://help-for-early-years-providers.education.gov.uk/areas-of-learning/communication-and-language/interactions) | 1 |
| [Help for early years providers: Listening and understanding](https://help-for-early-years-providers.education.gov.uk/areas-of-learning/communication-and-language/listening-and-understanding) | 1 |
| [Help for early years providers: Exploring words](https://help-for-early-years-providers.education.gov.uk/areas-of-learning/literacy/exploring-words) | 1 |
| [Help for early years providers: Reading comprehension](https://help-for-early-years-providers.education.gov.uk/areas-of-learning/literacy/reading-comprehension) | 1 |
| [Help for early years providers: Writing](https://help-for-early-years-providers.education.gov.uk/areas-of-learning/literacy/writing) | 1 |
| [Help for early years providers: Numbers](https://help-for-early-years-providers.education.gov.uk/areas-of-learning/mathematics/numbers) | 1 |
| [Help for early years providers: Patterns](https://help-for-early-years-providers.education.gov.uk/areas-of-learning/mathematics/patterns) | 1 |
| [Help for early years providers: Spatial reasoning](https://help-for-early-years-providers.education.gov.uk/areas-of-learning/mathematics/spatial-reasoning) | 1 |
| [Help for early years providers: Emotions](https://help-for-early-years-providers.education.gov.uk/areas-of-learning/personal-social-and-emotional-development/emotions) | 1 |
| [Help for early years providers: Relationships](https://help-for-early-years-providers.education.gov.uk/areas-of-learning/personal-social-and-emotional-development/relationships) | 1 |
| [Help for early years providers: Sense of self](https://help-for-early-years-providers.education.gov.uk/areas-of-learning/personal-social-and-emotional-development/sense-of-self) | 1 |
| [Help for early years providers: Fine motor skills](https://help-for-early-years-providers.education.gov.uk/areas-of-learning/physical-development/fine-motor-skills) | 1 |
| [Help for early years providers: Gross motor skills](https://help-for-early-years-providers.education.gov.uk/areas-of-learning/physical-development/gross-motor-skills) | 1 |
| [Help for early years providers: Mental health for early years children](https://help-for-early-years-providers.education.gov.uk/health-and-wellbeing/mental-health-for-early-years-children) | 1 |
| [Help for early years providers: Screen use](https://help-for-early-years-providers.education.gov.uk/health-and-wellbeing/screen-use) | 1 |
| [Help for early years providers: Meeting the needs of all children](https://help-for-early-years-providers.education.gov.uk/support-for-practitioners/meeting-the-needs-of-all-children) | 1 |
| [Help for early years providers: SEND assessment, four broad areas of need](https://help-for-early-years-providers.education.gov.uk/support-for-practitioners/send-assessment/four-broad-areas) | 1 |
| [Help for early years providers: SEND assessment, setting targets](https://help-for-early-years-providers.education.gov.uk/support-for-practitioners/send-assessment/setting-targets) | 1 |
| [Help for early years providers: Working in partnership with parents and carers](https://help-for-early-years-providers.education.gov.uk/support-for-practitioners/working-in-partnership-with-parents-and-carers) | 1 |

### Berkshire Healthcare NHS FT (15 documents)

Licence: © Berkshire Healthcare NHS Foundation Trust — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Proprioception](https://www.berkshirehealthcare.nhs.uk/advice/sensory-processing/proprioception) | 5 |
| [Vestibular (movement) system](https://www.berkshirehealthcare.nhs.uk/advice/sensory-processing/vestibular-movement-system) | 4 |
| [Touch (tactile) system](https://www.berkshirehealthcare.nhs.uk/advice/sensory-processing/touch-tactile-system) | 3 |
| [Auditory (hearing) system](https://www.berkshirehealthcare.nhs.uk/advice/sensory-processing/auditory-hearing-system) | 1 |
| [Sensory circuits](https://www.berkshirehealthcare.nhs.uk/advice/sensory-processing/sensory-circuits) | 1 |
| [Visual (sight) system](https://www.berkshirehealthcare.nhs.uk/advice/sensory-processing/visual-sight-system) | 1 |

### NICHD (NIH) (12 documents)

Licence: US government work (NIH) — adapted and translated with attribution

| Page | Docs |
|---|---:|
| [What are the signs of learning disabilities?](https://www.nichd.nih.gov/health/topics/learning/conditioninfo/signs) | 7 |
| [What are the treatments for learning disabilities?](https://www.nichd.nih.gov/health/topics/learning/conditioninfo/treatment) | 4 |
| [How are learning disabilities diagnosed?](https://www.nichd.nih.gov/health/topics/learning/conditioninfo/diagnosed) | 1 |

### NIDCD (NIH) (10 documents)

Licence: US government work (NIH) — adapted and translated with attribution; US government work (NIH/NIDCD) — adapted and translated with attribution

| Page | Docs |
|---|---:|
| [Autism Spectrum Disorder: Communication Problems in Children](https://www.nidcd.nih.gov/health/autism-spectrum-disorder-communication-problems-children) | 3 |
| [Developmental Language Disorder](https://www.nidcd.nih.gov/health/developmental-language-disorder) | 3 |
| [Speech and Language Developmental Milestones](https://www.nidcd.nih.gov/health/speech-and-language) | 2 |
| [Stuttering](https://www.nidcd.nih.gov/health/stuttering) | 2 |

### HealthyChildren.org (AAP) (8 documents)

Licence: © American Academy of Pediatrics (HealthyChildren.org) — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Aggressive Behavior](https://healthychildren.org/English/ages-stages/toddler/Pages/Aggressive-Behavior.aspx) | 2 |
| [Understanding ADHD: Information for Parents](https://www.healthychildren.org/English/health-issues/conditions/adhd/Pages/Understanding-ADHD.aspx) | 2 |
| [Emotional Development: 2 Year Olds](https://www.healthychildren.org/English/ages-stages/toddler/Pages/Emotional-Development-2-Year-Olds.aspx) | 1 |
| [Language Development: 2 Year Olds](https://www.healthychildren.org/English/ages-stages/toddler/Pages/Language-Development-2-Year-Olds.aspx) | 1 |
| [What's the Best Way to Discipline My Child?](https://www.healthychildren.org/English/family-life/family-dynamics/communication-discipline/Pages/Disciplining-Your-Child.aspx) | 1 |
| [Early Signs of Autism in Children](https://www.healthychildren.org/English/health-issues/conditions/Autism/Pages/Early-Signs-of-Autism-Spectrum-Disorders.aspx) | 1 |

### ASHA (8 documents)

Licence: © American Speech-Language-Hearing Association — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Communication Milestones: 2 to 3 Years](https://www.asha.org/public/developmental-milestones/communication-milestones-2-to-3-years/) | 2 |
| [Learning Disabilities (Language-Based)](https://www.asha.org/public/speech/disorders/learning-disabilities/) | 2 |
| [Communication Milestones: 3 to 4 Years](https://www.asha.org/public/developmental-milestones/communication-milestones-3-to-4-years/) | 1 |
| [Communication Milestones: 4 to 5 Years](https://www.asha.org/public/developmental-milestones/communication-milestones-4-to-5-years/) | 1 |
| [Late Talker or Language Problem](https://www.asha.org/public/speech/disorders/late-blooming-or-language-problem/) | 1 |
| [Speech Sound Disorders](https://www.asha.org/public/speech/disorders/speech-sound-disorders/) | 1 |

### AAP / HealthyChildren.org (6 documents)

Licence: © American Academy of Pediatrics — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Temper Tantrums](https://www.healthychildren.org/English/family-life/family-dynamics/communication-discipline/Pages/Temper-Tantrums.aspx) | 3 |
| [Sensory Integration Therapy](https://www.healthychildren.org/English/health-issues/conditions/developmental-disabilities/Pages/Sensory-Integration-Therapy.aspx) | 3 |

### NICHD (6 documents)

Licence: Public domain (U.S. NIH/NICHD) — original Arabic text with attribution

| Page | Docs |
|---|---:|
| [When do children usually show symptoms of autism?](https://www.nichd.nih.gov/health/topics/autism/conditioninfo/symptoms-appear) | 1 |
| [Behavior Management Therapy for Autism](https://www.nichd.nih.gov/health/topics/autism/conditioninfo/treatments/behavioral-management) | 1 |
| [Early Intervention for Autism](https://www.nichd.nih.gov/health/topics/autism/conditioninfo/treatments/early-intervention) | 1 |
| [Joint Attention Therapy for Autism](https://www.nichd.nih.gov/health/topics/autism/conditioninfo/treatments/joint-attention) | 1 |
| [Parent-Mediated Therapy for Autism](https://www.nichd.nih.gov/health/topics/autism/conditioninfo/treatments/parent-mediated) | 1 |
| [Social Skills Training for Autism](https://www.nichd.nih.gov/health/topics/autism/conditioninfo/treatments/social-skills) | 1 |

### WHO (5 documents)

Licence: © WHO — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Autism (fact sheet, 17 September 2025)](https://www.who.int/news-room/fact-sheets/detail/autism-spectrum-disorders) | 3 |
| [Mental health of adolescents (fact sheet)](https://www.who.int/news-room/fact-sheets/detail/adolescent-mental-health) | 2 |

### National Autistic Society (5 documents)

Licence: © The National Autistic Society (UK) — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Focused and dedicated interests](https://www.autism.org.uk/advice-and-guidance/about-autism/focused-and-dedicated-interests) | 1 |
| [Preference for order, predictability or routine](https://www.autism.org.uk/advice-and-guidance/about-autism/preference-for-order-predictability-or-routine) | 1 |
| [Repeated movements and behaviour (stimming)](https://www.autism.org.uk/advice-and-guidance/about-autism/repeated-movements-and-behaviour-stimming) | 1 |
| [Demand avoidance](https://www.autism.org.uk/advice-and-guidance/behaviour/demand-avoidance) | 1 |
| [Masking](https://www.autism.org.uk/advice-and-guidance/behaviour/masking) | 1 |

### Center on the Developing Child, Harvard University (4 documents)

Licence: © Center on the Developing Child at Harvard University — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Enhancing and Practicing Executive Function Skills with Children from Infancy to Adolescence](https://developingchild.harvard.edu/resources/activities-guide/) | 4 |

### وزارة الصحة السعودية (3 documents)

Licence: © Saudi MOH — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [اضطراب طيف التوحد](https://www.moh.gov.sa/healthawareness/educationalcontent/babyhealth/pages/autism-spectrum-disorder.aspx) | 3 |

### Somerset NHS FT Children and Young People's Therapy Service (3 documents)

Licence: © Somerset NHS Foundation Trust — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Sensory System: Proprioception](https://www.somersetft.nhs.uk/children-and-young-peoples-therapy-service/sensory-system-proprioception/) | 3 |

### STAR Institute (3 documents)

Licence: © STAR Institute for Sensory Processing — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Sensory Processing Symptoms Checklist](https://sensoryhealth.org/basic/symptoms-checklist) | 2 |
| [Understanding Sensory Processing Disorder](https://sensoryhealth.org/basic/understanding-sensory-processing-disorder) | 1 |

### Gateshead Health NHS FT Children's Occupational Therapy (2 documents)

Licence: © Gateshead Health NHS Foundation Trust — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Sensory](https://www.gatesheadhealth.nhs.uk/services/childrens/childrens-occupational-therapy/sensory/) | 2 |

### Pennine Care NHS FT (HMR) Children's OT (2 documents)

Licence: © Pennine Care NHS Foundation Trust — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Sensory Processing Dysfunction pre-referral advice for schools](https://www.bury.gov.uk/asset-library/ot-pre-referral-advice-for-schools-sensory.pdf) | 2 |

### NICE guideline NG87 (2 documents)

Licence: © National Institute for Health and Care Excellence (NICE) — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Attention deficit hyperactivity disorder: diagnosis and management (Recommendations)](https://www.nice.org.uk/guidance/ng87/chapter/recommendations) | 2 |

### Sandwell and West Birmingham NHS Trust Children's Therapies (1 documents)

Licence: © Sandwell and West Birmingham NHS Trust — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Vestibular: Overview and Activities](https://www.swbh.nhs.uk/wp-content/uploads/2021/11/Childrens-Therapies-Vestibular-Overview-and-Activities.pdf) | 1 |

### NHS Forth Valley Children's OT (1 documents)

Licence: © NHS Forth Valley — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Heavy Work & Deep Pressure](https://nhsforthvalley.com/wp-content/uploads/2019/07/Heavy-Work-Deep-Pressure.pdf) | 1 |

### Doncaster and Bassetlaw Teaching Hospitals NHS FT (1 documents)

Licence: © Doncaster and Bassetlaw Teaching Hospitals NHS FT — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Children's Occupational Therapy: Sensory Advice](https://www.dbth.nhs.uk/services/childrens-occupational-therapy-sensory-advice/) | 1 |

### Health for Under 5s (NHS) (1 documents)

Licence: © Health for Under 5s (NHS) — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [ADHD in young children: What you need to know](https://healthforunder5s.co.uk/sections/foryou/adhd-in-young-children-what-you-need-to-know) | 1 |

### Leicestershire Partnership NHS Trust, Children's SLT (1 documents)

Licence: © Leicestershire Partnership NHS Trust — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Supporting Early Language Development](https://www.leicspart.nhs.uk/wp-content/uploads/2019/02/Supporting-Early-Language-Development.pdf) | 1 |

### Royal Wolverhampton NHS Trust (1 documents)

Licence: © The Royal Wolverhampton NHS Trust — used as evidence base only; original Arabic text with attribution

| Page | Docs |
|---|---:|
| [Sensory Issues Activity Pack](https://royalwolverhampton.nhs.uk/wp-content/uploads/2025/07/Sensory_Issues_Activity_Pack.pdf) | 1 |

