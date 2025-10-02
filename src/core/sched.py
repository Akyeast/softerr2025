import math
from core.utils import lcm

MAX_HYPERPERIOD = 10000

def is_core_schedulable(core, method="reservation"):
    """
    Core에 대해 schedulability 테스트
    method = 'reservation', 'drop_static', or 'drop_optimal'
    """
    tasks = core.tasks

    if method == "reservation":
        return tda_analysis_reservation(tasks)
    elif method in ["drop_static", "drop_optimal"]:
        return tda_analysis_drop(tasks)
    else:
        raise ValueError(f"Unknown method: {method}")


def is_task_schedulable(core, task, method="reservation"):
    """
    Core에 task를 추가한다고 가정하고 schedulability 테스트
    method = 'reservation' or 'drop'
    """
    tasks = core.tasks + [task]

    if method == "reservation":
        return tda_analysis_reservation(tasks)
    elif method == "drop":
        return tda_analysis_drop(tasks)
    else:
        raise ValueError(f"Unknown method: {method}")


def tda_analysis_reservation(tasks):
    """
    주어진 task 리스트(tasks)에 대해 reservation 기반 TDA 수행
    """
    critical_tasks = [task for task in tasks if max(task.criticality) == 1]

    periods = [task.period for task in tasks]
    # lcm_period = lcm(periods)
    lcm_period = min(lcm(periods), MAX_HYPERPERIOD)

    # release_points = set()
    deadline_points = set()
    epsilon = 1e-5

    for task in tasks:
        t = task.original_deadline
        while t <= lcm_period + 1e-5:
            deadline_points.add(t)
            t += task.period
        t = 0.0
        # while t <= lcm_period + 1e-5:
        #     release_points.add(t)
        #     t += task.period
    
    # event_points = sorted(release_points.union(deadline_points))
    event_points = sorted(deadline_points)
    # print(f'tda_analysis_reservation_num_of_event_points: {len(event_points)}')
    
    initial_max_exec = max((task.execution for task in critical_tasks), default=0)
    utilization = sum(task.execution / task.period for task in tasks)
    # print(f'tda_analysis_reservation_utilization: {utilization:.4f}')
    if utilization > 1.0:
        #print('tda_analysis_reservation: utilization > 1.0 → FALSE (early exit)')
        return False
    print(f'event_points is {event_points}')
    for t in event_points:
        # print(f't is {t}')
        
        # if t in release_points:
        #     total_ready = 0
        #     for task in tasks:
        #         release_count = max(math.floor((t - epsilon) / task.period) + 1, 0)
        #         total_ready += release_count * task.execution

        #     total_ready += initial_max_exec
        #     # print(f'total ready after reservation: {total_ready}/{t}')
        #     if total_ready <= t:
        #         # print(f'tda_analysis_reservation: fast TRUE')
        #         return True

        if t in deadline_points:
            total_demand = 0
            for task in tasks:
                job_count = max(math.floor((t - task.original_deadline) / task.period) + 1, 0)
                total_demand += job_count * task.execution
                # print(f'job_count: {job_count}, demand of task {task} is {job_count * task.execution}')

            past_critical_tasks = [
                task for task in critical_tasks
                if t >= task.original_deadline
            ]
            print(f'lcm_period: {lcm(periods)}')
            print(f't = {t}')
            print(f'tasks: {tasks}')
            print(f'past_critical_tasks: {past_critical_tasks}')
            print(f'critical_tasks: {critical_tasks}')
            max_exec = max((task.execution for task in past_critical_tasks), default=0)
            print(f'max_exec in past_critical_tasks: {max_exec}')
            max_exec_real = max((task.execution for task in critical_tasks), default=0)
            print(f'max_exec in critical_tasks: {max_exec_real}')
            print(f'total demand before reservation: {total_demand}/{t}')
            total_demand += max_exec
            print(f'total demand after reservation: {total_demand}/{t}')

            if total_demand > t:
                print(f'tda_analysis_reservation: FALSE')
                print(f'utilization: {utilization}')
                return False

    print(f'tda_analysis_reservation: TRUE')
    print(f'utilization: {utilization}')
    return True


def tda_analysis_drop(tasks):
    """
    주어진 task 리스트(tasks)에 대해 drop 기반 TDA 수행
    """
    periods = [task.period for task in tasks]
    
    # lcm_period = lcm(periods)
    lcm_period = min(lcm(periods), MAX_HYPERPERIOD)

    # release_points = set()
    deadline_points = set()
    epsilon = 1e-5

    for task in tasks:
        t = task.deadline
        while t <= lcm_period + 1e-5:
            deadline_points.add(t)
            t += task.period
        t = 0.0
        # while t <= lcm_period + 1e-5:
        #     release_points.add(t)
        #     t += task.period

    # event_points = sorted(release_points.union(deadline_points))
    event_points = sorted(deadline_points)

    utilization = sum(task.execution / task.period for task in tasks)
    ## print(f'tda_analysis_reservation_utilization: {utilization:.4f}')
    if utilization > 1.0:
        ## print('tda_analysis_reservation: utilization > 1.0 → FALSE (early exit)')
        return False

    for t in event_points:
        # if t in release_points:
        #     total_ready = 0
        #     for task in tasks:
        #         release_count = max(math.floor((t - epsilon) / task.period)+ 1, 0)
        #         total_ready += release_count * task.execution

        #     if total_ready <= t:
        #         return True

        if t in deadline_points:
            total_demand = 0
            for task in tasks:
                job_count = max(math.floor((t - task.deadline) / task.period) + 1, 0)
                total_demand += job_count * task.execution

            if total_demand > t:
                return False

    return True
