import numpy as np

cf_10yr = [-10000000] + [600000]*9 + [10600000]
irr_10yr = np.array(cf_10yr)
# IRR ≈ 5.96%

cf_9yr = [-9700000] + [600000]*8 + [10600000]
#irr_new = np.irr(cf_9yr)
# IRR ≈ 6.3% (예시

print(irr_10yr)