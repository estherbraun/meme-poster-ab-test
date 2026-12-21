"""Do meme posters work? Full analysis of the poster experiment.

Usage:  python analysis/analyze.py data/survey.csv
Output: results/survey/ (or results/sample/ for the fake data)
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

EVENTS = ["Stress relief", "Summer planning", "Funded internship"]
OUTCOMES = ["index", "interest", "relevance", "likely"]
TRAITS = {
    "fresh_soph": "First-year or sophomore",
    "senior": "Senior",
    "looking_job": "Looking for a job or internship",
    "visited_cc": "Has visited a career center",
    "attended_ev": "Has attended a career-center event",
    "res_school": "Uses school as a career resource",
    "res_social": "Uses social media",
    "res_web": "Uses career websites or blogs",
    "res_family": "Uses family or friends",
}
CONTROLS = "fresh_soph + looking_job + visited_cc + attended_ev + res_school"


def load(path):
    """Read the Qualtrics export: one row per student."""
    df = pd.read_csv(path)
    df.columns = ["arm", "grade", "looking", "visited", "resources", "attended"] + [
        f"c{i}" for i in range(18)
    ]
    res = df.resources.fillna("")
    return df.assign(
        student=range(len(df)),
        meme=(df.arm == "treatment").astype(int),
        fresh_soph=df.grade.isin(["Freshman", "Sophomore"]).astype(int),
        senior=(df.grade == "Senior").astype(int),
        looking_job=(df.looking == "Yes").astype(int),
        visited_cc=(df.visited == "Yes").astype(int),
        attended_ev=(df.attended == "Yes").astype(int),
        res_school=res.str.contains("My school").astype(int),
        res_social=res.str.contains("Social Media").astype(int),
        res_web=res.str.contains("Formal career").astype(int),
        res_family=res.str.contains("Family").astype(int),
        res_youtube=res.str.contains("Youtube").astype(int),
    )


def to_long(df):
    """Reshape to one row per student per event (64 students x 3 events = 192)."""
    rows = []
    for _, r in df.iterrows():
        start = 9 if r.meme else 0  # control answers are c0-c8, meme answers c9-c17
        for e, event in enumerate(EVENTS):
            interest, relevance, likely = (r[f"c{start + 3 * e + k}"] for k in range(3))
            rows.append(dict(student=r.student, event=event, interest=interest,
                             relevance=relevance, likely=likely))
    long = pd.DataFrame(rows)
    long["index"] = long[["interest", "relevance", "likely"]].mean(axis=1)
    if long.isna().any().any():
        raise ValueError("Some ratings are missing")
    return long.merge(df[["student", "meme", "res_youtube", *TRAITS]], on="student")


def clustered_ols(formula, data):
    """OLS with standard errors clustered by student (each gives 3 ratings)."""
    return smf.ols(formula, data).fit(
        cov_type="cluster", cov_kwds={"groups": data["student"]})


def effect(model, term="meme"):
    low, high = model.conf_int().loc[term]
    return dict(effect=float(model.params[term]), se=float(model.bse[term]),
                p=float(model.pvalues[term]), ci_low=float(low), ci_high=float(high))


def balance(df):
    """Did randomization give us two similar groups?"""
    rows = []
    for col, label in TRAITS.items():
        control, meme = df.loc[df.meme == 0, col], df.loc[df.meme == 1, col]
        rows.append(dict(trait=label, control=control.mean(), meme=meme.mean(),
                         p=stats.ttest_ind(meme, control).pvalue))
    joint = smf.ols("meme ~ " + " + ".join(TRAITS), df).fit()
    return pd.DataFrame(rows), float(joint.f_pvalue)


def power(sd, n_per_arm, true_effect):
    """Smallest effect we could reliably detect, and power at a given effect."""
    se = sd * np.sqrt(2 / n_per_arm)
    crit = stats.norm.ppf(0.975)
    mde = (crit + stats.norm.ppf(0.80)) * se
    at_effect = stats.norm.sf(crit - true_effect / se) + stats.norm.cdf(-crit - true_effect / se)
    return dict(sd=float(sd), min_detectable_effect=float(mde), power_at_estimate=float(at_effect))


def randomization_p(scores, meme, draws=10_000, seed=572):
    """Shuffle who got the memes many times. How often is the gap this big by luck?"""
    rng = np.random.default_rng(seed)
    def gap(m):
        return scores[m == 1].mean() - scores[m == 0].mean()
    actual = abs(gap(meme))
    return float(np.mean([abs(gap(rng.permutation(meme))) >= actual for _ in range(draws)]))


def run(path):
    df = load(path)
    long = to_long(df)
    per_student = long.groupby("student").agg(index=("index", "mean"), meme=("meme", "first"))

    # 1. Average effect of memes, with event fixed effects
    average = {o: effect(clustered_ols(f"{o} ~ meme + C(event)", long)) for o in OUTCOMES}
    with_controls = effect(clustered_ols(f"index ~ meme + C(event) + {CONTROLS}", long))

    # 2. Is the effect the same for every event? (joint test of the interactions)
    inter = clustered_ols("index ~ meme * C(event)", long)
    terms = [t for t in inter.params.index if t.startswith("meme:")]
    joint = inter.wald_test(", ".join(f"{t} = 0" for t in terms), use_f=True, scalar=True)

    # 3. Effect for each event on its own (one row per student, so HC2 errors)
    by_event = pd.DataFrame([
        dict(event=ev, outcome=o,
             **effect(smf.ols(f"{o} ~ meme", long[long.event == ev]).fit(cov_type="HC2")))
        for ev in EVENTS for o in OUTCOMES])

    # 4. Only meme-group students listed YouTube as a resource. Does dropping them matter?
    no_youtube = long[(long.event == "Stress relief") & (long.res_youtube == 0)]
    robust = effect(smf.ols("index ~ meme", no_youtube).fit(cov_type="HC2"))

    table, joint_p = balance(df)
    results = dict(
        students=len(df), ratings=len(long),
        per_arm=df.arm.value_counts().to_dict(),
        balance_joint_p=joint_p,
        average_effect=average,
        average_effect_with_controls=with_controls,
        randomization_inference_p=randomization_p(
            per_student["index"].to_numpy(), per_student["meme"].to_numpy()),
        event_interaction_p=float(joint.pvalue),
        stress_relief_without_youtube_users=robust,
        power=power(per_student["index"].std(), int(df.meme.sum()), average["index"]["effect"]),
    )
    return results, table, by_event, long


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    results, table, by_event, _ = run(sys.argv[1])
    out = Path("results") / Path(sys.argv[1]).stem
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(results, indent=2))
    table.round(3).to_csv(out / "balance.csv", index=False)
    by_event.round(3).to_csv(out / "effects_by_event.csv", index=False)

    print(json.dumps(results, indent=2))
    print("\nBalance\n", table.round(2).to_string(index=False))
    print("\nEffect by event\n", by_event.round(3).to_string(index=False))
