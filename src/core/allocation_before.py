from core.lockstep_core import LockstepCoreManager
from core.sched import is_core_schedulable
from core.rerun import is_core_rerunable, find_max_r_for_task
from core.lockstep_task import LockstepTaskSet

def worstfit_allocation(lockstep_tasks, num_cores, fault_handling="reservation", drop_static_r=0.7):
    """
    LockstepTaskSet을 worst-fit 방식으로 코어에 할당
    - lockstep_tasks: LockstepTaskSet 객체
    - num_cores: 사용할 코어 수
    - fault_handling: 'reservation' / 'drop_static' / 'drop_optimal'
    
    반환: (성공 여부, LockstepCoreManager 객체)
    """

    core_manager = LockstepCoreManager(num_cores)

    # Non-Critical과 Critical 분리
    nc_tasks = [task for task in lockstep_tasks.tasks if max(task.criticality) == 0]
    c_tasks = [task for task in lockstep_tasks.tasks if max(task.criticality) == 1]

    # --- 추가: Utilization 내림차순 정렬 ---
    # nc_tasks.sort(key=lambda t: t.utilization, reverse=True)
    # c_tasks.sort(key=lambda t: t.utilization, reverse=True)

    # --- 추가: Period 오름차순 정렬 ---
    nc_tasks.sort(key=lambda t: t.period, reverse=False)
    c_tasks.sort(key=lambda t: t.period, reverse=False)

    # 1. Non-Critical Task 먼저 할당
    for task in nc_tasks:
        assigned = False
        sorted_cores = sorted(core_manager.cores, key=lambda c: c.utilization)

        for core in sorted_cores:
            core.assign_task(task)

            schedulable = is_core_schedulable(core, method=fault_handling)
            rerunable = True
            if fault_handling.startswith("drop"):
                rerunable = is_core_rerunable(core)

            if schedulable and rerunable:
                core.schedulable = True
                core.rerunable = True
                assigned = True
                break
            else:
                # rollback
                core.tasks.pop()
                core.utilization -= task.utilization

        if not assigned:
            return False, core_manager

    # 2. Critical Task 나중에 할당
    for task in c_tasks:
        assigned = False
        sorted_cores = sorted(core_manager.cores, key=lambda c: c.utilization)

        for core in sorted_cores:
            core.assign_task(task)

            # Fault Handling Policy에 따라 r 설정
            if fault_handling == "drop_static":
                task.set_r(drop_static_r)
            elif fault_handling == "drop_optimal":
                find_max_r_for_task(core, task)
            # reservation이면 r=1 유지

            schedulable = is_core_schedulable(core, method=fault_handling)
            rerunable = True
            if fault_handling.startswith("drop"):
                rerunable = is_core_rerunable(core)

            if schedulable and rerunable:
                core.schedulable = True
                core.rerunable = True
                assigned = True
                break
            else:
                # rollback
                core.tasks.pop()
                core.utilization -= task.utilization
                task.set_r(1.0)
            
            #print(f'Worstfit allocater: next Core')
        #print(f'Worstfit allocater: {assigned}')

        if not assigned:
            #print(f'Worstfit allocater: FALSE')
            return False, core_manager
        
        #print(f'Worstfit allocater: next Task')
    return True, core_manager

def bestfit_allocation(lockstep_tasks, num_cores, fault_handling="reservation", drop_static_r=0.7):
    """
    LockstepTaskSet을 best-fit 방식으로 코어에 할당
    - NC task는 target_nc_ratio 이하까지 먼저 배치 (best-fit)
    - 나머지 NC도 계속 best-fit으로 넣음
    - C task도 best-fit으로 넣되, TDA + rerun 고려
    """

    core_manager = LockstepCoreManager(num_cores)
    cores = core_manager.cores

    # Task 분리 및 정렬
    nc_tasks = sorted(
        [t for t in lockstep_tasks.tasks if max(t.criticality) == 0],
        key=lambda t: t.period
    )
    c_tasks = sorted(
        [t for t in lockstep_tasks.tasks if max(t.criticality) == 1],
        key=lambda t: t.period
    )

    # 비율 계산용
    total_nc_util = sum(t.utilization for t in nc_tasks)
    total_c_util = sum(t.utilization for t in c_tasks)
    total_util = total_nc_util + total_c_util
    target_nc_ratio = total_nc_util / total_util if total_util > 0 else 0.7
    target_nc_ratio = min(max(target_nc_ratio, 0.01), 0.99)

    current_nc_util = 0.0
    current_total_util = 0.0

    # 1. NC task 비율 조건 만족할 때까지 넣기
    for task in nc_tasks:
        new_nc_util = current_nc_util + task.utilization
        new_total_util = current_total_util + task.utilization
        ratio = new_nc_util / new_total_util

        if ratio <= target_nc_ratio + 1e-4:
            assigned = False
            for core in sorted(cores, key=lambda c: c.utilization):
                core.assign_task(task)
                if is_core_schedulable(core, method=fault_handling):
                    core.schedulable = True
                    assigned = True
                    break
                core.tasks.pop()
                core.utilization -= task.utilization
            if not assigned:
                return False, core_manager

            current_nc_util = new_nc_util
            current_total_util = new_total_util
        else:
            break

    # 2. 나머지 NC task 계속 넣음
    remaining_nc_tasks = [t for t in nc_tasks if t not in sum([c.tasks for c in cores], [])]
    for task in remaining_nc_tasks:
        assigned = False
        for core in sorted(cores, key=lambda c: c.utilization):
            core.assign_task(task)
            if is_core_schedulable(core, method=fault_handling):
                core.schedulable = True
                assigned = True
                break
            core.tasks.pop()
            core.utilization -= task.utilization
        if not assigned:
            return False, core_manager

    # 3. C task 배치 (r 고려)
    for task in c_tasks:
        assigned = False
        for core in sorted(cores, key=lambda c: c.utilization):
            core.assign_task(task)

            if fault_handling == "drop_static":
                task.set_r(drop_static_r)
            elif fault_handling == "drop_optimal":
                find_max_r_for_task(core, task)
            else:
                task.set_r(1.0)

            schedulable = is_core_schedulable(core, method=fault_handling)
            rerunable = True
            if fault_handling.startswith("drop"):
                rerunable = is_core_rerunable(core)

            if schedulable and rerunable:
                core.schedulable = True
                core.rerunable = True
                assigned = True
                break
            else:
                core.tasks.pop()
                core.utilization -= task.utilization
                task.set_r(1.0)

        if not assigned:
            return False, core_manager

    return True, core_manager

def ours_allocation(lockstep_tasks, num_cores):
    """
    ours allocation with:
    1. NC task → all cores (reservation + drop), best-fit
    2. C task → reservation cores, utilization desc + best-fit
    3. remaining C task → drop cores, max-r-fit
    """
    for num_reserve in range(0, num_cores + 1):
        reserve_core_manager = LockstepCoreManager(num_reserve)
        drop_core_manager = LockstepCoreManager(num_cores - num_reserve)

        reserve_cores = reserve_core_manager.cores
        drop_cores = drop_core_manager.cores
        all_cores = reserve_cores + drop_cores

        nc_tasks = [t for t in lockstep_tasks.tasks if max(t.criticality) == 0]
        c_tasks = [t for t in lockstep_tasks.tasks if max(t.criticality) == 1]

        # 1. NC → all cores, best-fit
        for task in sorted(nc_tasks, key=lambda t: t.period, reverse=False):
            assigned = False
            sorted_cores = sorted(all_cores, key=lambda c: c.utilization)
            for core in sorted_cores:
                core.assign_task(task)
                if is_core_schedulable(core, method="drop_optimal"):
                    core.schedulable = True
                    assigned = True
                    break
                core.tasks.pop()
                core.utilization -= task.utilization
            if not assigned:
                break  # NC task 배치 실패

        else:
            # 2. C → reservation cores, period asc + best-fit
            assigned_critical = []
            for task in sorted(c_tasks, key=lambda t: t.period):
                assigned = False
                sorted_cores = sorted(reserve_cores, key=lambda c: c.utilization)
                for core in sorted_cores:
                    core.assign_task(task)
                    task.set_r(1.0)
                    if is_core_schedulable(core, method="reservation"):
                        core.schedulable = True
                        assigned_critical.append(task)
                        assigned = True
                        break
                    core.tasks.pop()
                    core.utilization -= task.utilization
                if not assigned:
                    continue  # drop으로 넘김

            # 3. C → drop cores, max-r-fit + period desc
            remaining_c = sorted(
                [t for t in c_tasks if t not in assigned_critical],
                key=lambda t: t.period,
                reverse=True
            )

            for task in remaining_c:
                best_core = None
                best_r = -1
                for core in drop_cores:
                    core.assign_task(task)
                    r = find_max_r_for_task(core, task)
                    if is_core_schedulable(core, method="drop_optimal") and is_core_rerunable(core):
                        if r > best_r:
                            best_core = core
                            best_r = r
                    core.tasks.pop()
                    core.utilization -= task.utilization
                    task.set_r(1.0)

                if best_core is not None:
                    best_core.assign_task(task)
                    task.set_r(best_r)
                    best_core.schedulable = True
                    best_core.rerunable = True
                else:
                    break  # C task 배치 실패

            else:
                core_manager = LockstepCoreManager(num_cores)
                core_manager.cores = reserve_cores + drop_cores
                return True, core_manager

    return False, None


def oursplus_wfbased_allocation(lockstep_tasks, num_cores):
    """
    ours+ 방식으로 코어에 LockstepTasks를 할당
    - Reservation Core 수를 0개부터 num_cores개까지 증가시키면서 시도
    - Reservation Core는 Critical Task만 worst-fit 방식으로 reservation 기반 TDA로 할당
    - Rerun Core는 남은 Task를 ours 방식 (drop-optimal)으로 할당
    """

    # 0개 Reservation Core부터 num_cores개 Reservation Core까지 순차 시도
    for num_reserve in range(0, num_cores + 1):

        # Reservation Core, Rerun Core 분리
        reserve_core_manager = LockstepCoreManager(num_reserve)
        rerun_core_manager = LockstepCoreManager(num_cores - num_reserve)

        reserve_cores = reserve_core_manager.cores
        rerun_cores = rerun_core_manager.cores

        # Task 분리
        nc_tasks = [task for task in lockstep_tasks.tasks if max(task.criticality) == 0]
        c_tasks = [task for task in lockstep_tasks.tasks if max(task.criticality) == 1]

        # print(f'nc_tasks type: {type(nc_tasks)}')

        if num_reserve > 0:
            reservation_success, temp_reserve_manager = worstfit_allocation(
                LockstepTaskSet(c_tasks),
                num_reserve,
                fault_handling="reservation"
            )

            if not reservation_success:
                continue  # 이 num_reserve는 실패, 다음 num_reserve로

            # 예약된 코어들의 상태 복사
            for i, core in enumerate(reserve_cores):
                core.tasks = temp_reserve_manager.cores[i].tasks
                core.utilization = temp_reserve_manager.cores[i].utilization
                core.schedulable = temp_reserve_manager.cores[i].schedulable

            # Reservation에 할당된 Critical Task 제외
            assigned_critical_tasks = [task for core in reserve_cores for task in core.tasks]
            remaining_c_tasks = [task for task in c_tasks if task not in assigned_critical_tasks]
        else:
            remaining_c_tasks = c_tasks  # Reservation 없으면 모든 C Task가 남음

        # Step 2: Rerun Core에 나머지 Task 배정 (ours)
        remaining_tasks = nc_tasks + remaining_c_tasks

        ours_success, temp_rerun_manager = ours_allocation(
            LockstepTaskSet(remaining_tasks),
            num_cores=num_cores - num_reserve
        )

        if not ours_success:
            continue  # 이 num_reserve는 실패, 다음 num_reserve로

        # 정상적으로 배정되었으면, 모든 코어 합치기
        core_manager = LockstepCoreManager(num_cores)
        core_manager.cores = reserve_cores + rerun_cores

        # ours로 배정한 rerun_cores 상태 반영
        for i, core in enumerate(rerun_cores):
            core.tasks = temp_rerun_manager.cores[i].tasks
            core.utilization = temp_rerun_manager.cores[i].utilization
            core.schedulable = temp_rerun_manager.cores[i].schedulable
            core.rerunable = temp_rerun_manager.cores[i].rerunable

        return True, core_manager

    # 모든 Reservation 수에 대해 실패했다면
    return False, None
