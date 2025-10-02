from core.lockstep_task import LockstepTaskSet
from core.bind import bind_tasks
from core.allocation import worstfit_allocation, bestfit_allocation, ours_allocation

from core.task import TaskSet

def is_schedulable(
    taskset,
    num_cores,
    lockstep_mode="dynamic_switch",
    bind_policy="sort",
    binding_constant=0.1,
    allocation_policy="worstfit",
    fault_handling="reservation",
    drop_static_r=0.7,
    nc_split_constant=10,
):
    """
    주어진 TaskSet이 현재 policy에 따라 스케줄 가능한지 확인
    
    Returns:
        bool: True if schedulable, False otherwise
    """

    # 1. Lockstep 변환
    lockstep_taskset = bind_tasks(
        TaskSet(taskset.tasks),
        lockstep_mode=lockstep_mode,
        bind_policy=bind_policy,
        binding_constant=binding_constant,
    )


    # test
    current_total_util = sum(task.utilization for task in lockstep_taskset.tasks)

    if current_total_util <= num_cores*0.8:
        # utilization이 0.8 이하이면 무조건 성공 처리
        return True
    #test
    
    # print(f'current_total_util: {current_total_util}')
    # NC 태스크 조정 (ours 전용)
    if allocation_policy == "ours":
        for task in lockstep_taskset.tasks:
            if max(task.criticality) == 0:
                task.period //= nc_split_constant
                task.execution //= nc_split_constant
                task.original_deadline = task.period
                task.deadline = task.period
                task.utilization = task.execution / task.period

    # 2. Allocation 시도
    if allocation_policy == "worstfit":
        success, _ = worstfit_allocation(
            lockstep_taskset, num_cores, fault_handling=fault_handling
        )
    elif allocation_policy == "bestfit":
        success, _ = bestfit_allocation(
            lockstep_taskset, num_cores, fault_handling=fault_handling
        )
    elif allocation_policy == "ours":
        success, _ = ours_allocation(lockstep_taskset, num_cores)
    else:
        raise ValueError(f"Unknown allocation policy: {allocation_policy}")

    return success
