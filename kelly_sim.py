import random
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INITIAL_CAPITAL = 1_000_000
ROUNDS = 100
WIN_PROB = 0.6
SIMULATIONS = 10_000  # simulations per bet size

# Test bet fractions from 1% to 99% of current capital
bet_fractions = np.arange(0.01, 1.00, 0.01)


def simulate(bet_fraction, simulations=SIMULATIONS):
    final_capitals = []
    for _ in range(simulations):
        capital = INITIAL_CAPITAL
        for _ in range(ROUNDS):
            if capital <= 0:
                break
            bet = capital * bet_fraction
            if random.random() < WIN_PROB:
                capital += bet
            else:
                capital -= bet
        final_capitals.append(capital)
    return final_capitals


print(f"Running simulations ({len(bet_fractions)} bet sizes x {SIMULATIONS:,} simulations each)...\n")

results = {}
for frac in bet_fractions:
    finals = simulate(frac)
    results[frac] = {
        "mean": np.mean(finals),
        "median": np.median(finals),
        "log_mean": np.mean(np.log(np.maximum(finals, 1))),  # Kelly: maximize E[log(capital)]
        "ruin_pct": np.mean(np.array(finals) < INITIAL_CAPITAL * 0.01) * 100,
    }

# Find optimum by different criteria
best_mean_frac = max(results, key=lambda f: results[f]["mean"])
best_median_frac = max(results, key=lambda f: results[f]["median"])
best_log_frac = max(results, key=lambda f: results[f]["log_mean"])

kelly_theoretical = WIN_PROB - (1 - WIN_PROB)  # = 0.20 for this game

print("=" * 60)
print(f"{'OPTIMIZATION RESULTS':^60}")
print("=" * 60)
print(f"  Kelly criterion (theoretical):  {kelly_theoretical*100:.0f}% of capital")
print(f"  Best bet (mean capital):        {best_mean_frac*100:.0f}% of capital")
print(f"  Best bet (median capital):      {best_median_frac*100:.0f}% of capital")
print(f"  Best bet (log-criterion):       {best_log_frac*100:.0f}% of capital")
print("=" * 60)

print(f"\nTop 5 bets by median final capital:")
top5 = sorted(results.items(), key=lambda x: x[1]["median"], reverse=True)[:5]
for frac, r in top5:
    print(f"  {frac*100:5.0f}%  ->  median ${r['median']:>15,.0f}  |  mean ${r['mean']:>15,.0f}  |  ruin risk {r['ruin_pct']:5.1f}%")

print(f"\nComparison of fixed bet sizes:")
for target in [0.05, 0.10, 0.20, 0.40, 0.50]:
    frac = min(results.keys(), key=lambda f: abs(f - target))
    r = results[frac]
    print(f"  {frac*100:5.0f}%  ->  median ${r['median']:>15,.0f}  |  mean ${r['mean']:>15,.0f}  |  ruin risk {r['ruin_pct']:5.1f}%")

# Plot
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

fracs_pct = [f * 100 for f in bet_fractions]
medians = [results[f]["median"] for f in bet_fractions]
means = [results[f]["mean"] for f in bet_fractions]
ruin = [results[f]["ruin_pct"] for f in bet_fractions]

axes[0].plot(fracs_pct, medians, label="Median", color="steelblue", linewidth=2)
axes[0].plot(fracs_pct, means, label="Mean", color="orange", linewidth=2, linestyle="--")
axes[0].axvline(kelly_theoretical * 100, color="green", linestyle=":", linewidth=2, label=f"Kelly ({kelly_theoretical*100:.0f}%)")
axes[0].axvline(best_median_frac * 100, color="red", linestyle=":", linewidth=2, label=f"Sim optimum ({best_median_frac*100:.0f}%)")
axes[0].set_xlabel("Bet size (% of capital)")
axes[0].set_ylabel("Final capital ($)")
axes[0].set_title("Final capital by bet size")
axes[0].legend()
axes[0].grid(True, alpha=0.3)

axes[1].plot(fracs_pct, ruin, color="crimson", linewidth=2)
axes[1].axvline(kelly_theoretical * 100, color="green", linestyle=":", linewidth=2, label=f"Kelly ({kelly_theoretical*100:.0f}%)")
axes[1].set_xlabel("Bet size (% of capital)")
axes[1].set_ylabel("% of simulations losing >99% of capital")
axes[1].set_title("Ruin risk by bet size")
axes[1].legend()
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig("kelly_simulation.png", dpi=150)
print("\nChart saved: kelly_simulation.png")
