import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from analyze import two_proportion_ztest, lift_and_ci, required_sample_size, decision
from load_data import load_cookie_cats

df, summary = load_cookie_cats()
print(summary, "\n")

control = summary[summary["version"] == "gate_30"].iloc[0]
treat = summary[summary["version"] == "gate_40"].iloc[0]

for metric in ["retention_1", "retention_7"]:
    c_conv, c_n = int(control[metric]), int(control["users"])
    t_conv, t_n = int(treat[metric]), int(treat["users"])

    z, p = two_proportion_ztest(c_conv, c_n, t_conv, t_n)
    abs_lift, rel_lift, lo, hi = lift_and_ci(c_conv, c_n, t_conv, t_n)
    label, msg, color = decision(p, lo, hi)

    print(f"--- {metric} ---")
    print(f"Control:   {c_conv}/{c_n} = {c_conv/c_n:.4f}")
    print(f"Treatment: {t_conv}/{t_n} = {t_conv/t_n:.4f}")
    print(f"z={z:.3f}, p={p:.4f}")
    print(f"abs_lift={abs_lift:+.4f}, rel_lift={rel_lift:+.4f}")
    print(f"95% CI for lift: ({lo:+.4f}, {hi:+.4f})")
    print(f"Decision: {label} — {msg}\n")

print("Required sample per group (baseline 0.20, 5% relative MDE, 80% power):",
      required_sample_size(0.20, 0.05))
