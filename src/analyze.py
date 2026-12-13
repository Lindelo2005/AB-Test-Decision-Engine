import numpy as np
from statsmodels.stats.proportion import proportions_ztest
from statsmodels.stats.power import zt_ind_solve_power

def two_proportion_ztest(control_conv, control_n, treat_conv, treat_n):
    counts = np.array([treat_conv, control_conv])
    nobs = np.array([treat_n, control_n])
    z_stat, p_value = proportions_ztest(counts, nobs, alternative="two-sided")
    return float(z_stat), float(p_value)

def lift_and_ci(control_conv, control_n, treat_conv, treat_n):
    p_c = control_conv / control_n
    p_t = treat_conv / treat_n
    abs_lift = p_t - p_c
    rel_lift = abs_lift / p_c if p_c > 0 else np.nan
    se = np.sqrt(p_c * (1 - p_c) / control_n + p_t * (1 - p_t) / treat_n)
    z_crit = 1.959963984540054
    ci_lower = abs_lift - z_crit * se
    ci_upper = abs_lift + z_crit * se
    return float(abs_lift), float(rel_lift), float(ci_lower), float(ci_upper)

def required_sample_size(baseline_rate, mde_relative, alpha=0.05, power=0.8):
    p1 = baseline_rate
    p2 = baseline_rate * (1 + mde_relative)
    effect_size = abs(p2 - p1) / np.sqrt((p1 * (1 - p1) + p2 * (1 - p2)) / 2)
    n = zt_ind_solve_power(effect_size=effect_size, alpha=alpha,
                           power=power, alternative="two-sided")
    return int(np.ceil(n))

def decision(p_value, ci_lower, ci_upper, alpha=0.05):
    if p_value < alpha and ci_lower > 0:
        return "SHIP IT", "The treatment is significantly better. Roll it out.", "green"
    if p_value < alpha and ci_upper < 0:
        return "STOP", "The treatment is significantly worse. Do not ship.", "red"
    return ("NEED MORE DATA",
            "No statistically significant difference. Keep the control for now.",
            "orange")
