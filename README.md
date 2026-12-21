# Job skill tag audit

**170 of 200 predicted tags were right.** Across 50 synthetic jobs, the model missed 57 of 227 requested skills. Optional skills accounted for 30 of those misses. Even when looking only at core skills, 21 of 50 jobs lost at least one.

[Read the one-page report](output/pdf/audit.pdf) · [Inspect all 50 judgments](labels.csv) · [Review the scorer](audit.py)

## What counted

I used the [descriptions](data/job-descriptions-tagged.csv) to establish the expected skills before comparing predictions. Each distinct job and skill pair counts once. A skill must appear on the [supplied list](data/skill-list.csv) and in an explicit skill clause. I made no inferences from the title, general duties or communication boilerplate.

- **Core** includes required skills, knowledge the employer asks for and tools used every day.
- **Optional** includes bonuses, nice-to-haves and skills described as a plus. These count toward extraction because the employer asks for them. They should stay optional in student matching. For example, JD038 lists Machine Learning as a bonus even though it appears in the title.
- **Right** means a prediction matches an expected skill after alias mapping. **Wrong** covers every other prediction, including off-list tags. **Missing** means the model supplied no matching tag for an expected skill.

The labels preserve original predictions in `right` and `wrong`. The `core`, `optional` and `missing` columns use the supplied vocabulary. A blank cell means none. Multiple entries use semicolons.

### Alias decisions

I accepted six equivalent forms in context, covering 16 tags. Excel → Microsoft Excel, Financial Modeling → Financial Modelling, JS → JavaScript, ML → Machine Learning, Node → Node.js and Postgres → PostgreSQL.

I rejected two broader terms. API leaves out REST (JD023) and Social Media leaves out Marketing (JD045). Each creates one wrong prediction and one missing skill. Accepting both instead would give 172/200 precision (86.0%) and 55/227 missed (24.2%).

## Results across all 50 jobs

| Measure | Count | Rate |
| --- | ---: | ---: |
| Precision, right / predicted | 170 / 200 | 85.0% |
| Recall, found / requested | 170 / 227 | 74.9% |
| Missed / requested | 57 / 227 | 25.1% |
| Core skills missed | 27 / 177 | 15.3% |
| Optional skills missed | 30 / 50 | 60.0% |
| Jobs missing at least one skill | 39 / 50 | 78.0% |
| Jobs with exactly the right set | 4 / 50 | 8.0% |

### Three failure patterns

1. **Wrong additions (30).** Eighteen fell outside the list after alias mapping, including Teamwork in JD001. Twelve were listed skills with no evidence in the job, such as SAP in JD004 and Kubernetes in JD012. A vocabulary check alone would still let those twelve through.
2. **Core omissions (27).** JD002 drops React from daily work. JD010 keeps only Recruiting and loses Interviewing and HR Operations. JD043 keeps bonus Git while missing required REST APIs and PostgreSQL.
3. **Optional omissions (30).** JD006 loses nice-to-have Prototyping, JD017 loses bonus GST and JD031 loses SQL described as a plus. All three phrasings show the gap.

## First change to test

Require the tagger to return one allowed skill, its exact supporting phrase and its core or optional status for each skill in the request clauses. This gives a reviewer a way to spot skipped clauses and reject unsupported tags. It also keeps bonus skills out of eligibility filters.

Freeze these labels and compare both versions on the same 50 jobs. Require fewer than 27 core misses, fewer than 30 optional misses and at least 85% precision. Check that no bonus becomes mandatory. These are regression targets for these templates. A fresh sample would be needed to assess generalization.

## Reproduce

Run `python3 audit.py` with Python 3.9+ and no external packages. It rewrites [labels.csv](labels.csv) and prints the pooled counts and rates. Run `git diff --exit-code -- labels.csv` to check the saved judgments. The extractor handles the phrasing in the two supplied files only.
