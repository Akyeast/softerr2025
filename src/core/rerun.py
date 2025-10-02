import math

def is_core_rerunable(core):
    """
    Core에 대해 rerunability 체크
    """
    return rerunability_analysis(core.tasks)

def is_task_rerunable(core, task):
    """
    Core에 task를 추가한다고 가정했을 때 rerunability 체크
    """
    return rerunability_analysis(core.tasks + [task])

def find_max_r_for_task(core, task, epsilon=1e-4):
    """
    주어진 task에 대해 core에 추가했을 때
    rerunability를 만족하는 가장 큰 r을 binary search로 찾아 설정.
    """
    low = 0.0
    high = 1.0
    best_r = 0.0

    original_deadline = task.original_deadline

    while high - low > epsilon:
        mid = (low + high) / 2

        # r을 mid로 임시 설정
        tightened_deadline = mid * original_deadline
        task.set_r(mid)
        task.deadline = tightened_deadline

        if is_task_rerunable(core, task):
            best_r = mid
            low = mid  # r을 더 키워볼 수 있음
        else:
            high = mid  # r을 줄여야 함

    # 최종 best_r 적용
    
    task.set_r(best_r)
    # print(f'task.r = {task.r}')
    
    task.deadline = best_r * original_deadline

    return best_r


def rerunability_analysis(tasks):
    """
    주어진 task 리스트(tasks)에 대해 rerunability 체크
    모든 critical task가 independent하게 rerunable해야 함
    """
    critical_tasks = [task for task in tasks if max(task.criticality) == 1]
    non_critical_tasks = [task for task in tasks if max(task.criticality) == 0]
    # print(f"non_critical_tasks: {non_critical_tasks}")
    if not critical_tasks:
        # print(f'rerunability test: TRUE')
        return True

    for critical_task in critical_tasks:
        execution = critical_task.execution
        deadline = critical_task.deadline
        original_deadline = critical_task.original_deadline

        rerun_interval = original_deadline - deadline
        # print(f'rerun_interval: {rerun_interval}')
        available_rerun_space = 0
        # print(f'num of nc tasks: {len(non_critical_tasks)}')
        for nc_task in non_critical_tasks:
            period = nc_task.period
            exec_time = nc_task.execution

            num_jobs = max(math.floor(rerun_interval / period) - 1, 0)
            # print(f'period: {period}, num_jobs: {num_jobs}')
            available_rerun_space += num_jobs * exec_time
        
        # print(f'rerun_space: {available_rerun_space}, execution: {execution}')
            
        # print(f'available rerun space: {available_rerun_space}')
        if available_rerun_space < execution:
            # print(f'rerunability test: FALSE')
            return False

    # print(f'rerunability test: TRUE')
    return True
