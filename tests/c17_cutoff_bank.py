from fractions import Fraction
import json
from public_tables import bank, check, key
from replay_r11 import load_plan
from paired_cutoff_core import public_test

frozen = bank()
profiles = []
for job in load_plan():
    for cutoff in job["cutoffs"]:
        profiles.append(key(job["n"],job["K"],job["B0"],Fraction(job["epsilon"]),cutoff))
assert len(profiles)==len(set(profiles))==60
for profile in profiles:
    check(frozen[profile])
public_test()
print(json.dumps({"status":"PASS","registered_settings":20,"frozen_arm_profiles":60}))
