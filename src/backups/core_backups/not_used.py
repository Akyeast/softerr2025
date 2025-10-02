#####################NOT Used below##########################

# def assign_critical_tda_reserve_rerun(core, c_tasks, delta):
#     mapped_tasks = [[] for _ in range(core)]
#     heuristic = 'wf'
#     assigned_cores = [0.0 for _ in range(core)]
#     index = 0

#     for task in c_tasks: 
#         #### get index
#         if heuristic == 'wf':
#             if min(assigned_cores) + task[1]/task[0] <= 1:
#                 index = argmin(assigned_cores)
#                 index_pair = index+1
#             else:
#                 return False, mapped_tasks, assigned_cores
#         elif heuristic == 'bf':
#             print('not implemented')
#         else:
#             raise ValueError("heuristic must be 'wf' or 'bf'")
        
#         #### tda_analysis
#         if tda_analysis(mapped_tasks[index] + [task], delta):
#             mapped_tasks[index].append(task)
#             mapped_tasks[index_pair].append(task)
#             utilization = task[1]/task[0]
#             assigned_cores[index] += utilization
#             assigned_cores[index_pair] += utilization
#         else:
#             return False, mapped_tasks, assigned_cores

#     ## reserve rerun
#     for i in range(core):
#         max_exec = 0
#         largest = None
#         for task in mapped_tasks[i]:
#             if task[2] == 1 and task[1] >= max_exec:
#                 ### always task[2] == 1  here
#                 max_exec = task[1]
#                 largest = task
#         if largest != None:
#             assigned_cores[i] += largest[1]/largest[0]            

#     # print("!!!!!!!!!!!!!!!!!!DS!!!!!!!!!!!!!")
#     # print(assigned_cores)

#     return True, mapped_tasks, assigned_cores

# def assign_critical_tda_reserve_rerun(core, c_tasks, delta):
#     mapped_tasks = [[] for _ in range(core)]
#     modified_list = []
#     for task in c_tasks: 
#         for i in range(core):
#             if tda_analysis(mapped_tasks[i] + [task], delta):
#                 mapped_tasks[i].append(task)
#                 modified_list.append((*task, i))
#                 break
#         else:
#             return False, [], []

#     assigned_utils = []
#     for i in range(core):
#         assigned_utils.append(0)
#         max_exec = 0
#         largest = mapped_tasks[i][0] if len(mapped_tasks[i]) > 0 else None
#         for task in mapped_tasks[i]:
#             utilization = task[1]/task[0]
#             assigned_utils[i] += utilization
#             if task[1] >= max_exec:
#                 max_exec = task[1]
#                 largest = task
#         if largest != None:
#             assigned_utils[i] += largest[1]/largest[0]

#     return True, modified_list, assigned_utils

# def get_num_core_dynamic_switching(tasks, delta=1.0, max_num_core=16, max_num_task=40):
#     num_core = 0
#     prms = []
#     mapped_tasks = []

#     is_schedulable = False

#     while not is_schedulable:
#         num_core += 2
        
#         if num_core > max_num_core:
#             num_core -= 2
#             break        
        
#         is_schedulable, prms, mapped_tasks = check_schedulable_dynamic_switching(tasks, delta, num_core)
        

#         # print(f'DEBUG_only_lockstep___3: {num_task}')

#     return num_core, prms, mapped_tasks