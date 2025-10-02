from core.lockstep_task import LockstepTask, LockstepTaskSet
from core.bind import bind_tasks
from core.allocation import worstfit_allocation, bestfit_allocation, ours_allocation

from core.task import TaskSet

def get_num_schedulable_tasks(
    taskset,
    num_cores,
    lockstep_mode="dynamic_switch",
    bind_policy="sort",
    binding_constant=0.1,
    allocation_policy="worstfit",
    fault_handling="reservation",
    drop_static_r=0.7,
    nc_split_constant = 10,
):
    """
    TaskSet을 하나씩 늘려가며 최대 몇 개까지 스케줄 가능한지 체크합니다.

    Args:
        taskset (TaskSet): 원본 TaskSet
        num_cores (int): 사용할 코어 수
        lockstep_mode (str): 'only_lockstep' or 'dynamic_switch'
        bind_policy (str): 'sort' or 'iterative'
        binding_constant (float): iterative 바인딩에서 threshold 증가량
        allocation_policy (str): 'worstfit', 'bestfit', 'ours', 'oursplus'
        fault_handling (str): 'reservation', 'drop_static', 'drop_optimal'
        drop_static_r (float): drop_static 사용할 때 r 값

    Returns:
        (schedulable_num_tasks, success_flag, core_manager)
    """

    current_tasks = []
    schedulable_count = 0
    success = False
    final_core_manager = None

    for task in taskset.tasks:
        current_tasks.append(task)

        # 1. Lockstep 변환
        lockstep_taskset = bind_tasks(
            TaskSet(current_tasks),
            lockstep_mode=lockstep_mode,
            bind_policy=bind_policy,
            binding_constant=binding_constant,
        )

        # test
        current_total_util = sum(task.utilization for task in lockstep_taskset.tasks)

        if current_total_util <= num_cores*0.8:
            # utilization이 0.8 이하이면 무조건 성공 처리
            schedulable_count += 1
            continue
        #test

        # 2. Allocation
        if allocation_policy == "worstfit":
            success, core_manager = worstfit_allocation(
                lockstep_taskset, num_cores, 
                fault_handling=fault_handling,
            )
        elif allocation_policy == "bestfit":
            success, core_manager = bestfit_allocation(
                lockstep_taskset, num_cores, 
                fault_handling=fault_handling,
            )
        elif allocation_policy == "ours":
            # nc split
            for task in lockstep_taskset.tasks:
                if max(task.criticality) == 0:
                    task.period //= nc_split_constant
                    task.execution //= nc_split_constant
                    task.original_deadline = task.period
                    task.deadline = task.period
                    task.utilization = task.execution / task.period

            success, core_manager = ours_allocation(lockstep_taskset, num_cores)

        if success:
            schedulable_count += 1
            final_core_manager = core_manager
        else:
            # print(f'num_task: task assign break, return')
            break
    # print(f'num_task: policy-{lockstep_mode}+{allocation_policy} return {schedulable_count}')
    # print(f'num_task: policy-{lockstep_mode}+{allocation_policy} return {final_core_manager}')
    return schedulable_count, final_core_manager
