# Do meme posters work? A randomized A/B test

**We tested whether meme-style posters make students more interested in career events than plain, brand-standard posters. Across all three events, we found no clear lift. But the memes raised ratings for one event, a stress-relief drop-in, by 1.62 points on a 0–10 scale (p = 0.005).**

![Effect of the meme poster on ratings for each event, with 95% confidence intervals](results/survey/effect_by_event.png)

| At a glance | |
|---|---|
| **Design** | Randomized survey experiment: 64 college students, 32 per group, 3 real Boston University career events |
| **Methods** | Balance checks, OLS with event fixed effects, clustered standard errors, interaction tests, randomization inference, power analysis |
| **Tools** | Python (pandas, statsmodels, SciPy, matplotlib), Qualtrics |

## My role

This was a four-person team project. I created the six posters and ran the Python analysis: balance checks, regressions, and power analysis.

## The question

BU's Center for Career Development promotes a lot of events, and students see a lot of posters. Humor might help a poster stand out. It might also make a serious event look less credible. We tested it instead of guessing.

## The experiment

![The six posters: plain versions on top, meme versions below](images/posters.png)

- Qualtrics randomly assigned each student to see either three plain posters or three meme posters.
- The event name, date, time, and location stayed the same. Only the design and wording changed.
- Students rated each event from 0 to 10 on interest, relevance to their career goals, and likelihood of attending. Our main score is the average of the three.

**Did randomization work?** Yes, as far as we can tell. The two groups did not differ significantly on any of nine background traits (joint test p = 0.33). One gap we checked separately: five students in the meme group listed YouTube as a career resource, and none did in the plain group (p = 0.053).

## What we found

| Event | Plain | Meme | Difference | p-value |
|---|---|---|---|---|
| **Stress relief** | 3.70 | 5.32 | **+1.62** | **0.005** |
| Summer planning | 5.49 | 4.82 | −0.67 | 0.35 |
| Funded internship | 5.71 | 6.00 | +0.29 | 0.69 |
| **All events** | 4.97 | 5.38 | +0.42 | 0.43 |

1. **The average hid the real story.** Overall, the lift was small and could easily be chance. But the effect was different across events (p = 0.010).
2. **The stress-relief gain came mostly from relevance**, which rose from 2.66 to 5.06.
3. **The result holds up to a stricter test.** Checking three events gives luck three chances, so we used a Bonferroni cutoff of 0.017. The stress-relief result (0.005) still passes. It also holds when we leave out the five YouTube users (+1.51, p = 0.015).

## What we recommended

- **Match the poster's tone to the event.** Humor seems to fit relaxed, community events. A clear, professional poster is the safer choice when deadlines or money are involved.
- **Test new styles before switching.** The next step is a live A/B test on Handshake that counts RSVPs and check-ins instead of ratings.

## What this can't tell you

- **The sample is small.** With 32 students per group, we could only reliably detect effects of about 1.5 points. "No clear lift" does not mean "no lift."
- **The event-by-event comparison was not planned in advance.** It is a strong lead that needs a second test.
- **Ratings are not attendance.** Saying you would go is different from going.
- **There was one meme per event.** We can't separate "humor works for this event" from "this was the funniest poster."
- **The sample was not random.** Students came from our own networks, and the stress-relief event had already passed when they rated it.

If we did it again, we would run the power analysis before collecting data, not after.

![Power curve showing the smallest effect the experiment could detect](results/survey/power.png)

## How the analysis works

| Choice | Why |
|---|---|
| Event fixed effects | Some events are more popular no matter what the poster looks like |
| Standard errors clustered by student | Each student gave three ratings, so the 192 ratings are not independent |
| Meme × event interactions | Tests whether memes work better for some events than others |
| Randomization inference | Shuffles the groups 10,000 times to check the main result without relying on a model (p = 0.44) |

## Run it yourself

```bash
pip install -r requirements.txt
python data/make_sample_data.py              # makes fake data
python analysis/analyze.py data/sample.csv
python analysis/figures.py data/sample.csv
```

Student responses are private, so this repo includes a script that makes **fake** data in the same format. The code will run, but it won't reproduce the numbers above. The real group-level results are in [`results/survey`](results/survey).

```
analysis/analyze.py         balance checks, models, power
analysis/figures.py         charts
data/make_sample_data.py    fake data generator
data/README.md              what each column means
results/survey/             real results: tables and charts
```

## Credits

Team project by four students for BA 572 (Business Experiments) at Boston University, Fall 2026. I used Claude to help with the posters, the code, and this write-up.
