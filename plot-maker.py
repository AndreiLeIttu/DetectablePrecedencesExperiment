import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ---- CONFIG ----
edge_finding_file = "output-edge-finding.csv"
detectable_precedences_file = "output-detectable-precedences.csv"
combination_file = "output-combined-disjunctive.csv"
best_detectable_file = "output-final-dp.csv"
combination_dp_first_file = "combined-dp-first.csv"
combination_edge_finding_first_file = "combined-edge-finding-first.csv"

# ---- LOAD CSVs ----
cols = ["instance", "t_end", "conflicts", "lbd", "nogood_len", "time"]

edge_finding = pd.read_csv(edge_finding_file, header=None, names=cols)
detectable_prec = pd.read_csv(detectable_precedences_file, header=None, names=cols)
combination = pd.read_csv(combination_file, header=None, names=cols)
best_detectable_prec = pd.read_csv(best_detectable_file, header=None, names=cols)

dp_first = pd.read_csv(combination_dp_first_file, header=None, names=cols)
edge_finding_first = pd.read_csv(combination_edge_finding_first_file, header=None, names=cols)

# ---- KEEP ONLY RELEVANT COLUMNS ----
edge_finding = edge_finding[["instance", "conflicts"]]
detectable_prec = detectable_prec[["instance", "conflicts"]]  # kept, not used
combination = combination[["instance", "conflicts"]]
best_detectable_prec = best_detectable_prec[["instance", "conflicts"]]

dp_first = dp_first[["instance", "conflicts"]]
edge_finding_first = edge_finding_first[["instance", "conflicts"]]

# ---- MERGE ON INSTANCE ----
df = dp_first.merge(edge_finding_first, on="instance", suffixes=("_dp_first", "_edge_finding_first"))

# ---- REMOVE INVALID VALUES FOR LOG SCALE ----
df = df[(df["conflicts_dp_first"] > 0) &
        (df["conflicts_edge_finding_first"] > 0)]

# ---- FIND INSTANCES WHERE COMBINATION IS BETTER ----
best_faster = df[df["conflicts_dp_first"] < df["conflicts_edge_finding_first"]]
regular_faster = df[df["conflicts_dp_first"] > df["conflicts_edge_finding_first"]]
equal_conflicts = df[df["conflicts_dp_first"] == df["conflicts_edge_finding_first"]]

print("Instances where the DP First is faster:")
print(best_faster[["instance", "conflicts_dp_first", "conflicts_edge_finding_first"]])

# ---- PLOT ----
plt.figure(figsize=(6, 6), dpi=300)

ax = plt.gca()
ax.set_xscale("log")
ax.set_yscale("log")

# Scatter plot
plt.scatter(
    best_faster["conflicts_dp_first"],
    best_faster["conflicts_edge_finding_first"],
    color="red",
    label="DP First lower conflicts",
    zorder=3
)

plt.scatter(
    regular_faster["conflicts_dp_first"],
    regular_faster["conflicts_edge_finding_first"],
    color="#4169e1",
    label="Edge Finding First lower conflicts",
    alpha=0.8
)

plt.scatter(
    equal_conflicts["conflicts_dp_first"],
    equal_conflicts["conflicts_edge_finding_first"],
    color="gray",
    label="Equal conflicts",
    alpha=0.8
)

# Diagonal y = x
min_val = min(df["conflicts_dp_first"].min(),
              df["conflicts_edge_finding_first"].min())

max_val = max(df["conflicts_dp_first"].max(),
              df["conflicts_edge_finding_first"].max())

x = np.logspace(np.log10(min_val), np.log10(max_val), 1000)
plt.plot(x, x, linestyle="--")

# Labels
plt.xlabel("Num. of conflicts (DP First)", fontsize=10)
plt.ylabel("Num. of onflicts (Edge Finding First)", fontsize=10)

plt.legend()
plt.tight_layout()
plt.subplots_adjust(left=0.2, bottom=0.2)
plt.show()