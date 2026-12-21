# Data

The real survey answers are **not in this repo**, because they came from students. Only group-level results are shared.

`make_sample_data.py` creates `sample.csv`, a **fake** file with the same columns, so you can run the code.

| Columns | What they hold |
|---|---|
| `arm` | `control` (plain posters) or `treatment` (meme posters) |
| `grade`, `looking`, `visited`, `resources`, `attended` | Background questions, asked before anyone saw a poster |
| 9 control ratings, then 9 treatment ratings | For each of the 3 events: interest, relevance, likelihood of attending (0–10) |
