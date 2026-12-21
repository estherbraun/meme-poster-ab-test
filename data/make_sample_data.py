"""Make FAKE survey data with the same columns as the real survey.

The real answers are private. This file lets anyone run the code.
The ratings are random, so the results from this file mean nothing.

Usage: python data/make_sample_data.py
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(0)
N = 64
RESOURCES = ["My school", "Social Media", "Formal career websites", "Family or friends", "Youtube"]

arm = rng.permutation(["control"] * (N // 2) + ["treatment"] * (N // 2))
data = {
    "arm": arm,
    "grade": rng.choice(["Freshman", "Sophomore", "Junior", "Senior"], N),
    "looking": rng.choice(["Yes", "No"], N),
    "visited": rng.choice(["Yes", "No"], N),
    "resources": [",".join(rng.choice(RESOURCES, rng.integers(1, 4), replace=False)) for _ in range(N)],
    "attended": rng.choice(["Yes", "No"], N),
}
# Each student only rates the posters from their own group
for group in ["control", "treatment"]:
    for event in ["stress", "summer", "internship"]:
        for question in ["interest", "relevance", "likely"]:
            ratings = rng.integers(0, 11, N).astype(float)
            data[f"{group}_{event}_{question}"] = np.where(arm == group, ratings, np.nan)

pd.DataFrame(data).to_csv("data/sample.csv", index=False)
print("Wrote data/sample.csv (fake data)")
