# A detector finds 80% of the 50 faulty parts among 1,000 and also flags 10% of the 950 sound ones.
flagged_faulty, flagged_sound = 40, 95
print(f"{flagged_faulty / (flagged_faulty + flagged_sound):.2f}")
# prints: 0.30
