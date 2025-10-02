import random
import json

def UUniFastDiscard(n, u, nsets, max_utils):
    resolution = 0.01
    sets = []
    while len(sets) < nsets:
        utilizations = []
        sumU = u
        for i in range(1, n):
            nextSumU = sumU * random.random() ** (1.0 / (n - i))
            util = sumU - nextSumU
            util = round(util / resolution) * resolution  # <- 여기서 세분화
            utilizations.append(util)
            sumU = nextSumU

        utilizations.append(round(sumU / resolution) * resolution)  # 마지막 값도 반올림

        if all(ut <= max_utils for ut in utilizations):
            sets.append(utilizations)
    return sets

def VariableUUniFast(u, nsets, max_utils):
    resolution=0.01
    sets = []
    while len(sets) < nsets:
        utilizations = []
        remaining = u

        while remaining > 0:
            util = random.uniform(0.001, min(max_utils, remaining))
            util = round(util / resolution) * resolution
            utilizations.append(util)
            remaining -= util

            if remaining < 0.001:
                break

        # utilizations.append(round((u-remaining) / resolution) * resolution)  # 마지막 값도 반올림
        if all(ut <= max_utils for ut in utilizations):
            sets.append(utilizations)

    return sets

def SimpleRandom(n, nsets, max_utils):
    """
        Simple Random algorithm
        generates task with utilization [0, task_max_utilization]
    """
    sets = []
    
    for _ in range(nsets):
        utilizations = []
        for _ in range(n):
            utilizations.append(random.random() * max_utils)
        sets.append(utilizations)
    

    return sets

def SimpleFixed(n, nsets, max_utils):
    """
        Simple Random algorithm
        generates task with utilization [0, task_max_utilization]
    """
    sets = []
    
    for _ in range(nsets):
        utilizations = []
        for _ in range(n):
            utilizations.append(max_utils)
        sets.append(utilizations)
    

    return sets