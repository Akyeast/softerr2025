import random 
import json
import math
from generator.utils import UUniFastDiscard, SimpleRandom, SimpleFixed, VariableUUniFast
from scipy.stats import loguniform
from core.task import Task, TaskSet

def generate_tasksets(cfg):
    if "util_gen" not in cfg:
        tasksets_util = SimpleRandom(cfg['num_tasks'], cfg['num_task_sets'], cfg['task_max_utilization'])
    elif cfg["util_gen"] == 'random':
        tasksets_util = SimpleRandom(cfg['num_tasks'], cfg['num_task_sets'], cfg['task_max_utilization'])
    elif cfg["util_gen"] == 'fixed':
        tasksets_util = SimpleFixed(cfg['num_tasks'], cfg['num_task_sets'], cfg['task_max_utilization'])
    elif cfg["util_gen"] == 'uunifast':
        tasksets_util = VariableUUniFast(cfg['task_set_utilization'], cfg['num_task_sets'], cfg['task_max_utilization'])
    else:
        raise NotImplementedError

    critical_prob = cfg['critical_prob']
    criticality_per_state = cfg['criticality_per_state']
    nc_split_constant = cfg['nc_split_constant']
    gen_taskset = []
    # print(f'tasksets_util: {tasksets_util}')
    for task_set in tasksets_util:
        tasks = []
        # print(task_set)
        for task_util in task_set:
            if cfg['period_gen'] == "sampling":
                period = random.sample(cfg['period'], k=1)[0]
            elif cfg['period_gen'] == "uniform":
                period = random.randint(*cfg['period'])  # inclusive
            elif cfg['period_gen'] == "log":
                period = round(loguniform.rvs(*cfg['period']))
            else:
                raise NotImplementedError

            execution = max(math.floor(task_util * period), 1)
            deadline = period  # default: implicit deadline

            period *= nc_split_constant
            execution *= nc_split_constant
            deadline *= nc_split_constant

            critical_factor = 1 if random.random() < critical_prob else 0
            if criticality_per_state:
                if critical_factor == 1:
                    criticality = [1 if random.random() < 1.0 else 0 for _ in range(len(cfg['num_states_list']))]
                else:
                    criticality = [0] * len(cfg['num_states_list'])
            else:
                criticality = [critical_factor] * len(cfg['num_states_list'])

            tasks.append(Task(period, execution, deadline, criticality))

        gen_taskset.append(TaskSet(tasks))

    return gen_taskset

def generate_example_taskset():
    tasks = [
        Task(70, 5, 70, [0]),
        Task(90, 5, 90, [0]),
    ]
    return TaskSet(tasks)

if __name__ == '__main__':
    cfg = {
        'num_tasks': 5,
        'num_task_sets': 1,
        'task_max_utilization': 0.7,
        'period': [10, 30],
        'critical_prob': 0.5,
        'criticality_per_state': True,
        'num_states': 5,
        'num_states_list': [0],  # 기본 구조 맞추기 위해 필요
        'period_gen': 'uniform'
    }
    tasks = generate_tasksets(cfg)
    print(tasks[0])
