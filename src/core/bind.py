from core.lockstep_task import LockstepTask, LockstepTaskSet

def bind_tasks(taskset, lockstep_mode="dynamic_switch", bind_policy="sort", binding_constant=0.1):
    """
    주어진 TaskSet을 LockstepTaskSet으로 변환합니다.

    Args:
        taskset (TaskSet): 원본 TaskSet
        lockstep_mode (str): 'only_lockstep' or 'dynamic_switch'
        bind_policy (str): dynamic_switch 모드에서 사용할 바인딩 정책 ('sort', 'iterative')
        binding_constant (float): iterative 바인딩에서 threshold 증가량

    Returns:
        LockstepTaskSet: 변환된 LockstepTaskSet
    """
    tasks = taskset.tasks

    if lockstep_mode == "only_lockstep":
        # 모든 Task를 각각 LockstepTask로 변환
        lockstep_tasks = [LockstepTask(task) for task in tasks]
        #print(f'bind complete: {lockstep_mode}')

    elif lockstep_mode == "dynamic_switch":
        # Non-Critical / Critical Task 분리
        #print(f'bind : {lockstep_mode}')
        nc_tasks = [task for task in tasks if max(task.criticality) == 0]
        c_tasks = [task for task in tasks if max(task.criticality) == 1]

        # Non-Critical Task만 binding
        #print(f'bind : nc bind trial')
        binded_nc_tasks = bind_nc_tasks(nc_tasks, bind_policy, binding_constant)
        #print(f'bind : nc bind complete')

        # Critical Task는 각각 단일 LockstepTask로 변환
        binded_c_tasks = [LockstepTask(task) for task in c_tasks]

        lockstep_tasks = binded_nc_tasks + binded_c_tasks

    else:
        raise NotImplementedError(f"Unknown lockstep_mode: {lockstep_mode}")

    
    return LockstepTaskSet(lockstep_tasks)

def bind_nc_tasks(tasks, bind_policy="sort", binding_constant=0.1):
    """
    Non-Critical Task를 LockstepTask로 바인딩합니다.

    Args:
        tasks (List[Task]): Non-Critical Task 리스트
        bind_policy (str): 'sort' or 'iterative'
        binding_constant (float): iterative 정책에서 threshold 증가량

    Returns:
        List[LockstepTask]: 바인딩된 LockstepTask 리스트
    """
    tasks = sorted(tasks, key=lambda t: t.period)  # period 기준 오름차순 정렬
    binded_tasks = []

    if bind_policy == "sort":
        i = 0
        while i < len(tasks):
            if i + 1 < len(tasks):
                task_a = tasks[i]
                task_b = tasks[i+1]
                overhead = compute_binding_overhead(task_a, task_b)
                if overhead <= 2.0:
                    binded_tasks.append(LockstepTask(task_a, task_b))
                    i += 2
                else:
                    binded_tasks.append(LockstepTask(task_a))
                    i += 1
            else:
                binded_tasks.append(LockstepTask(tasks[i]))
                i += 1


    elif bind_policy == "iterative":
        unbinded_tasks = tasks.copy()
        threshold = 1.0 + binding_constant

        while unbinded_tasks:
            new_unbinded_tasks = []
            used = [False] * len(unbinded_tasks)

            for i in range(len(unbinded_tasks)):
                if used[i]:
                    continue
                task_a = unbinded_tasks[i]
                best_match = None
                best_overhead = float('inf')

                for j in range(i+1, len(unbinded_tasks)):
                    if used[j]:
                        continue
                    task_b = unbinded_tasks[j]
                    overhead = compute_binding_overhead(task_a, task_b)
                    if overhead <= threshold and overhead < best_overhead:
                        best_match = j
                        best_overhead = overhead

                if best_match is not None:
                    binded_tasks.append(LockstepTask(task_a, unbinded_tasks[best_match]))
                    used[i] = True
                    used[best_match] = True
                else:
                    new_unbinded_tasks.append(task_a)
                    used[i] = True

            if len(new_unbinded_tasks) == len(unbinded_tasks):
                if threshold >= 2:
                    break
                threshold += binding_constant

            unbinded_tasks = new_unbinded_tasks

        for task in unbinded_tasks:
            binded_tasks.append(LockstepTask(task))

    else:
        raise NotImplementedError(f"Binding policy {bind_policy} not supported.")
    #print(f'bind complete: {bind_policy}')

    return binded_tasks

def compute_binding_overhead(task_a, task_b):
    """
    두 Task를 바인딩했을 때의 오버헤드를 계산합니다.

    overhead = 2 * binded_utilization / (utilization_a + utilization_b)

    Args:
        task_a (Task)
        task_b (Task)

    Returns:
        float: binding overhead
    """
    util_a = task_a.utilization
    util_b = task_b.utilization
    binded_util = max(task_a.execution, task_b.execution) / min(task_a.period, task_b.period)
    return 2 * binded_util / (util_a + util_b)
