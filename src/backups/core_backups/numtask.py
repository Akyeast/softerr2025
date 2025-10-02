import json
from itertools import product
# from src.core.backups.task_sche_check import assign_nc2PRM, assign_nc_bind
from core.utils import argmin, argmax
from core.bind import bind_nc_tasks
from src.core.sched import tda_analysis_ol, tda_analysis_ds, tda_analysis_ours
from src.backups.partition import partition

# with open('cfg/prm_cfg.json', 'r') as f:
#     cfg = json.load(f)

# ################## cfg
# {
#     "num_task_sets": 2000,
#     "num_tasks": 80,
#     "max_num_task": 80,
#     "critical_prob_list": [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
#     "criticality_per_state": false,
#     "period": [10, 50],
#     "num_states_list": [1],
#     "num_states": 1,
#     "task_max_utilization": 0.3,
#     "max_util_list": [1.0],
#     "period_gen": "log",
#     "util_gen": "random",
#     "num_core": 8,
#     "max_num_core": 8,
#     "deltas": [1.0],
#     "binding_constant": 0.1,
#     "partitioning_constant": 0.1
# }

def get_num_task_schedulable(tasks, num_core=8, max_num_task=40,
                             fault_handling_policy="only_lockstep",
                             binding_policy="sort", binding_constant=0.1,
                             partitioning_policy="worstfit", partitioning_constant=0.1,
                             cfg={}):

    # print('NUM TASK::entrance!')
    
    num_task = 0
    is_schedulable = True
    num_task_schedulable = 0
    mapped_tasks = []
    mapped_ls_tasks = [[] for _ in range(num_core)]
    assigned_util = [0.0 for _ in range(num_core)]

    ## task binding debug
    # check_schedulable(tasks[0:max_num_task], num_core, max_num_task,
    #                   fault_handling_policy,
    #                   binding_policy, binding_constant,
    #                   partitioning_policy, partitioning_constant,
    #                   cfg)

    ## tda debug
    # # check_schedulable(tasks[0:max_num_task], num_core, max_num_task,
    #                     fault_handling_policy,
    #                     binding_policy, binding_constant,
    #                     partitioning_policy, partitioning_constant,
    #                     cfg)

    ## transform debug
    # check_schedulable(tasks[0:max_num_task], num_core, max_num_task,
    #                   fault_handling_policy,
    #                   binding_policy, binding_constant,
    #                   partitioning_policy, partitioning_constant,
    #                   cfg)
    
    while is_schedulable:
        # print("###############################")
        # print(f'num_task: {num_task}')
        # print("###############################")
        num_task += 1
        if num_task > max_num_task:
            break
        
        is_schedulable, mapped_tasks, assigned_util = check_schedulable(tasks[0:num_task], num_core, max_num_task,
                                                                        fault_handling_policy,
                                                                        binding_policy, binding_constant,
                                                                        partitioning_policy, partitioning_constant,
                                                                        cfg)
        # print("###############################")
        # print(f'is_schedulable: {is_schedulable}')
        # print(f'mapped_tasks: {mapped_tasks}')
        # print(f'assigned_util: {assigned_util}')
        # print("###############################")        

    num_task_schedulable = num_task - 1


    # num_task_schedulable = len(mapped_tasks)

    # print("###############################")
    # print(f'DEBUG_ds_overall: {len(mapped_tasks)}')
    # print("###############################")

    return num_task_schedulable, mapped_tasks, assigned_util

def check_schedulable(tasks, num_core=8, max_num_task=40,
                      fault_handling_policy="only_lockstep",
                      binding_policy="sort", binding_constant=0.1,
                      partitioning_policy="worstfit", partitioning_constant=0.1,
                      cfg={}):
    """
        Input: 
            [(period, execution, critical), (5, 3, 1), ...] 
        Output:
            Schedulable(1,0)
    """    
    is_schedulable = False
    mapped_ls_tasks = [[] for _ in range(num_core)]
    assigned_utils = [0.0 for _ in range(num_core)]
    
    # print("DYNAMIC_SWITCHING: taskbinding call")
    c_tasks = [task for task in tasks if task[2] == 1]
    nc_tasks = [task for task in tasks if task[2] == 0]

    nc_tasks_binded = []

    if fault_handling_policy == "only_lockstep":
        nc_tasks_binded = nc_tasks
    elif fault_handling_policy == "dynamic_switching" or fault_handling_policy == "ours":
        nc_tasks_binded, _ = bind_nc_tasks(nc_tasks, binding_policy, binding_constant)
    else:
        print('never reached??')
    # print("DYNAMIC_SWITCHING: return")
    
    #lockstep_tasks
    ls_tasks = c_tasks+nc_tasks_binded
    num_ls_core = (int)(num_core/2)
    # print(f'ls_tasks = {ls_tasks}')
    # print('DYNAMIC SWITCHING::call tda_analysis')
    
    # utilization overflow when partitioning
    overflow = False
    # print(f'{ls_tasks}, {num_ls_core}')
    overflow, mapped_ls_tasks, assigned_utils = partition(ls_tasks, num_ls_core,
                                                         partitioning_policy, partitioning_constant, 
                                                         cfg)
    # print(mapped_ls_tasks)
    # print(f'{mapped_ls_tasks}, {assigned_utils}')
    is_schedulable = tda_analysis(mapped_ls_tasks, num_ls_core, fault_handling_policy, cfg)


    # print(f'return is_schedulable: {is_schedulable}')
    # print(f'return mapped_ls_tasks: {mapped_ls_tasks}')
    # print(f'return assigned_util: {assigned_utils}')
    
    return is_schedulable, mapped_ls_tasks, assigned_utils

def tda_analysis(mapped_ls_tasks, num_ls_core=4, fault_handling_policy="worstfit", cfg={}):
    is_schedulable = True
    # print(num_ls_core)
    # return
    for core_index in range(num_ls_core):
        if fault_handling_policy == "only_lockstep":
            # print(f'tda_analysis_ol result: {tda_analysis_ol(mapped_ls_tasks[core_index])}')
            if not tda_analysis_ol(mapped_ls_tasks[core_index]):
                is_schedulable = False
        if fault_handling_policy == "dynamic_switching":
            if not tda_analysis_ds(mapped_ls_tasks[core_index]):
                is_schedulable = False
        if fault_handling_policy == "ours":
            if not tda_analysis_ours(mapped_ls_tasks[core_index]):
                is_schedulable = False

    
    return is_schedulable



def check_edf_schedulable(edf_schedulability_table, i):
    return all(edf_schedulability_table[i])