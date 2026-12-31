"""Largest safe variance-contract payout when settlement uses a one-hour average price (constant-product pool)."""
import numpy as np
F, DAYS = 33 / 65535, 28

def loss(g, rho):                    # attacker's TAO loss per TAO in the pool: push by g, others undo rho*g, attacker exits
    sg = np.sign(g); g = abs(g)      # a downward push is the mirror image with the roles of the two tokens swapped; treated as equal cost
    paid = np.exp(g / 2) - 1; a = 1 - np.exp(-g / 2); xr = np.exp(-(1 - rho) * g / 2)
    dump = 1 / xr - 1 / (xr + a); gradual = a * np.exp((1 - rho) * g)     # sell at once into the pool, or slowly at the residual price
    return paid - np.maximum(dump, gradual) + F * (paid + np.maximum(dump, gradual)), paid - dump + F * (paid + dump)

def safe_payout(y, rho, cap, natural, exit_="worst"):
    g = np.geomspace(1e-6, 1.2, 4000); d = np.minimum(g * (1 - rho / 2), cap)       # average displacement if others trade back evenly over the hour
    L = loss(g, rho)[0 if exit_ == "worst" else 1]; gain = 2 * d**2 + 2 * d * natural   # two daily returns change; `natural` = helpful gap between them
    N = np.min(np.where(gain > 0, L / gain, np.inf)); return max(0., N) * y * DAYS * cap**2

if __name__ == "__main__":
    for nm, y in (("deepest", 193_565), ("20th", 19_571)):
        for ex in ("dump", "worst"):
            for nat in (0., .06):
                print(f"{nm:8s} exit={ex:5s} natural gap={nat:.0%}", {f"rho {r:.0%}": round(safe_payout(y, r, .2, nat, ex)) for r in (0, .25, .5, .6, .75, .9, 1.)})
