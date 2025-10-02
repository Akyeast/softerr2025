from core.lockstep_core import LockstepCoreManager
from core.sched import is_core_schedulable
from core.rerun import is_core_rerunable, find_max_r_for_task
from core.lockstep_task import LockstepTaskSet


def _try_assign_task(core, task, fault_handling):
    core.assign_task(task)

    # drop_optimal은 r 계산 필요
    if fault_handling == "drop_optimal":
        find_max_r_for_task(core, task)
        ok1 = is_core_schedulable(core, method="drop_optimal") and is_core_rerunable(core)
        task.set_r(1.0)
        ok2 = is_core_schedulable(core, method="reservation")
        result = ok1 or ok2
    else:
        task.set_r(1.0)
        result = is_core_schedulable(core, method="reservation")

    if result:
        core.schedulable = True
        if fault_handling.startswith("drop"):
            core.rerunable = True
        return True

    # rollback
    core.tasks.pop()
    core.utilization -= task.utilization
    task.set_r(1.0)
    return False


def bestfit_allocation(lockstep_tasks, num_cores, fault_handling="reservation"):
    return _fit_allocation(lockstep_tasks, num_cores, fit="best", fault_handling=fault_handling)


def worstfit_allocation(lockstep_tasks, num_cores, fault_handling="reservation"):
    return _fit_allocation(lockstep_tasks, num_cores, fit="worst", fault_handling=fault_handling)


def _fit_allocation(lockstep_tasks, num_cores, fit, fault_handling):
    core_manager = LockstepCoreManager(num_cores)
    cores = core_manager.cores

    tasks = sorted(lockstep_tasks.tasks, key=lambda t: -t.utilization)  # 모든 태스크, 내림차순 정렬

    for task in tasks:
        assigned = False
        sorted_cores = sorted(cores, key=lambda c: c.utilization, reverse=(fit == "best"))
        for core in sorted_cores:
            if _try_assign_task(core, task, fault_handling):
                assigned = True
                break
        if not assigned:
            return False, core_manager

    return True, core_manager


def ours_allocation(lockstep_tasks, num_cores):
    nc_tasks = [t for t in lockstep_tasks.tasks if max(t.criticality) == 0]
    c_tasks = [t for t in lockstep_tasks.tasks if max(t.criticality) == 1]


    nc_util = sum(t.utilization for t in nc_tasks)
    target_nc_ratio = min(max(nc_util / num_cores if num_cores else 0.7, 0.01), 0.99)

    for num_reserve in range(num_cores + 1):
        reserve_manager = LockstepCoreManager(num_reserve)
        rerun_manager = LockstepCoreManager(num_cores - num_reserve)
        reserve_cores = reserve_manager.cores
        rerun_cores = rerun_manager.cores

        # --- [1] Rerun Core 배정 단계 ---
        assigned_nc_util = 0.0
        assigned_nc = []
        assigned_c = []

        # NC 태스크 배정 (best-fit, util desc)
        core_nc_utils = {core.id: 0.0 for core in rerun_cores}
        # print(f'target_nc_ratio: {target_nc_ratio}')
        # for task in sorted(nc_tasks, key=lambda t: -t.utilization): # utilization desc
        for task in sorted(nc_tasks, key=lambda t: t.period): # period asc
            if not rerun_cores: break  # 예외 처리
            assigned = False

            # for core in sorted(rerun_cores, key=lambda c: -c.utilization):  # Best-Fit
            for core in sorted(rerun_cores, key=lambda c: c.utilization):  # Worst-Fit
                projected_nc_util = core_nc_utils[core.id] + task.utilization
                # print(f'projected_nc_util: {projected_nc_util}')

                if projected_nc_util <= target_nc_ratio + 1e-4:
                    core.assign_task(task)
                    core.schedulable = True
                    core_nc_utils[core.id] += task.utilization
                    assigned_nc.append(task)
                    assigned = True
                    break

            if not assigned:
                break  # 배정 실패
        
        # print(core_nc_utils)
        # C 태스크 배정 (best-r-fit)
        # for task in sorted(c_tasks, key=lambda t: t.utilization): # utilization asc
        for task in sorted(c_tasks, key=lambda t: t.execution): # execution asc
            best_core, best_r = None, -1
            for core in rerun_cores:
                core.assign_task(task)
                r = find_max_r_for_task(core, task)
                if is_core_schedulable(core, method="drop_optimal") and is_core_rerunable(core):
                    if r > best_r:
                        best_core, best_r = core, r
                        # print("find it!!")
                core.tasks.pop()
                core.utilization -= task.utilization
                task.set_r(1.0)
            if best_core:
                best_core.assign_task(task)
                task.set_r(best_r)
                best_core.schedulable = True
                best_core.rerunable = True
                assigned_c.append(task)

        # NC 태스크 중 아직 배정되지 않은 것들
        remaining_nc = [t for t in nc_tasks if t not in assigned_nc]

        # 남은 NC 태스크를 Best-Fit으로 최대한 추가
        # for task in sorted(remaining_nc, key=lambda t: -t.utilization): # utilization desc
        for task in sorted(remaining_nc, key=lambda t: t.period): # period asc
            assigned = False

            # for core in sorted(rerun_cores, key=lambda c: -c.utilization): # Best-Fit
            for core in sorted(rerun_cores, key=lambda c: c.utilization): # Worst-Fit
                core.assign_task(task)
                if is_core_schedulable(core, method="drop_optimal"):
                    core.schedulable = True
                    assigned_nc.append(task)
                    assigned = True
                    # print(f'Assignd!!!!')
                    break
                core.tasks.pop()
                core.utilization -= task.utilization

        # --- [2] Reservation Core 배정 단계 ---
        # best-fit, util desc
        remaining_tasks = [
            t for t in lockstep_tasks.tasks
            if t not in assigned_nc and t not in assigned_c
        ]
    

        # remaining_nc_tasks = [t for t in remaining_tasks if max(t.criticality) == 0]
        # total_nc_util = sum(t.utilization for t in remaining_nc_tasks)
        # print(f'total_nc_util: {total_nc_util}')

        failed = False
        for task in sorted(remaining_tasks, key=lambda t: -t.utilization): # util desc
            assigned = False
            for core in sorted(reserve_cores, key=lambda c: -c.utilization):
                if _try_assign_task(core, task, "reservation"):
                    assigned = True
                    break
            if not assigned:
                failed = True
                break

        if not failed:
            final_manager = LockstepCoreManager(num_cores)
            final_manager.cores = reserve_cores + rerun_cores
            return True, final_manager

    return False, None