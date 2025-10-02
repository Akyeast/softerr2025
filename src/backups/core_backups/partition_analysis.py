# def partition_and_analysis_worstfit(ls_tasks, num_ls_core=4,
#                                     fault_handling_policy="only_lockstep",
#                                     partitioning_constant=0.1,
#                                     cfg={}):
    
#     is_schedulable = False
#     mapped_ls_tasks = [[] for _ in range(num_ls_core)]
#     assigned_utils = [0.0 for _ in range(num_ls_core)]

#     for task in ls_tasks:
#         worstfit_core_num = argmin(assigned_utils)
#         for core_num in range(0)

#         if fault_handling_policy == "only_lockstep":
#             if tda_analysis_ol(mapped_ls_tasks[worstfit_core_num]+[task]):
#                 mapped_ls_tasks[worstfit_core_num].append(task)
#                 assigned_utils[worstfit_core_num] += task[1]/task[0]
#             else:
#                 break       

#         elif fault_handling_policy == "dynamic_switching":
#             if tda_analysis_ds(mapped_ls_tasks[worstfit_core_num]+[task]):
#                 mapped_ls_tasks[worstfit_core_num].append(task)
#                 assigned_utils[worstfit_core_num] += task[1]/task[0]
#             else:
#                 break
            
#         elif fault_handling_policy == "ours":
#             if tda_analysis_ours(mapped_ls_tasks[worstfit_core_num]+[task]):
#                 mapped_ls_tasks[worstfit_core_num].append(task)
#                 assigned_utils[worstfit_core_num] += task[1]/task[0]
#             else:
#                 break

#         else:
#             print(f'never reached')
#     else:
#         is_schedulable = True
    
#     # print(is_schedulable)

#     return is_schedulable, mapped_ls_tasks, assigned_utils

# def partition_and_analysis_bestfit(ls_tasks, num_ls_core=4,
#                                     fault_handling_policy="only_lockstep",
#                                     partitioning_constant=0.1,
#                                     cfg={}):
    
#     is_schedulable = False
#     mapped_ls_tasks = [[] for _ in range(num_ls_core)]
#     assigned_utils = [0.0 for _ in range(num_ls_core)]

#     for task in ls_tasks:
#         bestfit_core_num = argmax(assigned_utils)

#         if fault_handling_policy == "only_lockstep":
#             if tda_analysis_ol(mapped_ls_tasks[bestfit_core_num]+[task]):
#                 mapped_ls_tasks[bestfit_core_num].append(task)
#                 assigned_utils[bestfit_core_num] += task[1]/task[0]
#             else:
#                 break       

#         elif fault_handling_policy == "dynamic_switching":
#             if tda_analysis_ds(mapped_ls_tasks[bestfit_core_num]+[task]):
#                 mapped_ls_tasks[bestfit_core_num].append(task)
#                 assigned_utils[bestfit_core_num] += task[1]/task[0]
#             else:
#                 break
            
#         elif fault_handling_policy == "ours":
#             if tda_analysis_ours(mapped_ls_tasks[bestfit_core_num]+[task]):
#                 mapped_ls_tasks[bestfit_core_num].append(task)
#                 assigned_utils[bestfit_core_num] += task[1]/task[0]
#             else:
#                 break

#         else:
#             print(f'never reached')
#     else:
#         is_schedulable = True
    
#     # print(is_schedulable)

#     return is_schedulable, mapped_ls_tasks, assigned_utils


# ################ TBD ##################
# def partition_and_analysis_exhaustive(ls_tasks, num_ls_core=4,
#                                     fault_handling_policy="only_lockstep",
#                                     partitioning_constant=0.1,
#                                     cfg={}):
    
#     is_schedulable = False
#     mapped_ls_tasks = [[] for _ in range(num_ls_core)]
#     assigned_utils = [0.0 for _ in range(num_ls_core)]

#     if fault_handling_policy == "only_lockstep":
#         print(f'fault_handling_policy is {fault_handling_policy}')

#     elif fault_handling_policy == "dynamic_switching":
#         print(f'fault_handling_policy is {fault_handling_policy}')
        
#     elif fault_handling_policy == "ours":
#         print(f'fault_handling_policy is {fault_handling_policy}')  
           
#     else:
#         print(f'never reached')

#     return is_schedulable, mapped_ls_tasks, assigned_utils
# ################ TBD ##################

# def transform_ls_tasks(ls_tasks, partitioning_constant=0.1):
#     transform_multipliers = []
#     transformed_ls_tasks = []

#     min_period = min(task[0] for task in ls_tasks)
#     min_exec = min(task[1] for task in ls_tasks)

#     for task in ls_tasks:
#         period, exec, criticality = task
        
#         period_multiplier, transformed_period = rounding_down_period_multiplier(period, min_period, partitioning_constant)
#         exec_multiplier, transformed_exec = rounding_up_exec_multiplier(exec, min_exec, partitioning_constant)
        
#         transform_multipliers.append((period_multiplier, exec_multiplier, criticality))
#         transformed_ls_tasks.append((transformed_period, transformed_exec, criticality))

#     return min_period, min_exec, transform_multipliers, transformed_ls_tasks

# def rounding_down_period_multiplier(period, min_period, partitioning_constant):
#     multiplier = 0

#     while min_period * (1+partitioning_constant)**multiplier <= period:
#         multiplier += 1
    
#     multiplier -= 1
#     transformed_period = min_period * (1+partitioning_constant)**multiplier
    
#     return multiplier, transformed_period

# def rounding_up_exec_multiplier(exec, min_exec, partitioning_constant):
#     multiplier = 0
#     transformed_period = min_exec

#     while min_exec * (1+partitioning_constant)**multiplier < exec:
#         multiplier += 1
    
#     transformed_exec = min_exec * (1+partitioning_constant)**multiplier
    
#     return multiplier, transformed_exec

# def classificate_tasks(transform_multipliers):
#     max_period_multiplier = max(multipliers[0] for multipliers in transform_multipliers)
#     max_exec_multiplier = max(multipliers[1] for multipliers in transform_multipliers)
    
#     # print(f'max_period = {max_period_multiplier}, max_exec = {max_exec_multiplier}')
#     task_classificated = [[0 for _ in range(max_exec_multiplier+1)] for _ in range(max_period_multiplier+1)]

#     for multiplier in transform_multipliers:
#         period_mult, exec_mult, _ = multiplier
#         task_classificated[period_mult][exec_mult] += 1

#     return task_classificated, max_period_multiplier, max_exec_multiplier

# def multipliers2tasks(transform_multipliers, min_period, min_exec, partitioning_constant):
#     transformed_ls_tasks = []
#     for pm, em, crit in transform_multipliers:
#         transformed_ls_tasks.append((min_period * (1+partitioning_constant)**pm, min_exec*(1+partitioning_constant)**em, crit))
#     return transformed_ls_tasks

# def construct_all_sub_tasksets(task_classificated):
    
#     options = []
#     for period_mult, exec_counts in enumerate(task_classificated):
#         for exec_mult, count in enumerate(exec_counts):
#             options.append([(period_mult, exec_mult, num_tasks) for num_tasks in range(count + 1)])

#     all_sub_tasksets = list(product(*options))

#     return all_sub_tasksets

# def check_sub_tasksets_match(all_sub_tasksets, i, k, l):
#     dict_i = {(pm, em): count for pm, em, count in all_sub_tasksets[i]}
#     dict_k = {(pm, em): count for pm, em, count in all_sub_tasksets[k]}
#     dict_l = {(pm, em): count for pm, em, count in all_sub_tasksets[l]}
    
#     for (pm, em), c_i_pmem in dict_i.items():
#         c_k_pmem = dict_k.get((pm, em), 0)
#         c_l_pmem = dict_l.get((pm, em), 0)
        
#         if c_i_pmem != c_k_pmem + c_l_pmem:
#             return False
    
#     return True