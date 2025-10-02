class LockstepCore:
    def __init__(self, core_id):
        self.id = core_id
        self.tasks = []
        self.utilization = 0.0
        self.schedulable = None   # 외부 schedulability test 결과
        self.rerunable = None     # 외부 rerunability test 결과

    def reset_r(self):
        """
        모든 task의 r을 1.0으로 초기화하고,
        deadline을 original_deadline로 복원합니다.
        """
        for task in self.tasks:
            task.set_r(1.0)

    def assign_task(self, task):
        """
        LockstepCore에 태스크 할당
        """
        self.tasks.append(task)
        self.utilization += task.utilization

    def clear_tasks(self):
        """
        LockstepCore 초기화 (태스크 목록, utilization, 결과 플래그 초기화)
        """
        self.tasks = []
        self.utilization = 0.0
        self.schedulable = None
        self.rerunable = None

    def get_average_r(self):
        r_values = [task.r for task in self.tasks if max(task.criticality) == 1]
        return sum(r_values) / len(r_values) if r_values else 1.0
    
    def get_task_tuples(self, state_num=None):
        """
        (period, execution, deadline, critical) 튜플 리스트 반환
        TDA나 rerunability test용
        """
        return [task.get_task(state_num) for task in self.tasks]

    def __str__(self):
        return (f"LockstepCore(id={self.id}, utilization={self.utilization:.2f}, "
                f"num_tasks={len(self.tasks)}, schedulable={self.schedulable}, rerunable={self.rerunable})")

    def __repr__(self):
        return self.__str__()


class LockstepCoreManager:
    def __init__(self, num_cores):
        self.cores = [LockstepCore(core_id=i) for i in range(num_cores)]

    def get_bestfit_core(self):
        """
        utilization이 가장 높은 코어 반환
        """
        return max(self.cores, key=lambda c: c.utilization)

    def get_worstfit_core(self):
        """
        utilization이 가장 낮은 코어 반환
        """
        return min(self.cores, key=lambda c: c.utilization)

    def is_all_schedulable(self):
        """
        모든 코어가 schedulable한지 확인
        (schedulable == None이면 실패로 간주)
        """
        return all(core.schedulable for core in self.cores)

    def is_all_rerunable(self):
        """
        모든 코어가 rerunable한지 확인
        (rerunable == None이면 실패로 간주)
        """
        return all(core.rerunable for core in self.cores)

    def reset(self):
        """
        모든 코어 초기화
        """
        for core in self.cores:
            core.clear_tasks()

    def get_total_utilization(self):
        """
        전체 코어의 총 utilization 반환
        """
        return sum(core.utilization for core in self.cores)

    def __str__(self):
        return "\n".join(str(core) for core in self.cores)

    def __repr__(self):
        return self.__str__()

    def get_average_r(self):
        r_values = []
        for core in self.cores:
            for task in core.tasks:
                if max(task.criticality) == 1:
                    r_values.append(task.r)
        return sum(r_values) / len(r_values) if r_values else 1.0
    
    def get_average_utilization(self):
        total_util = sum(core.utilization for core in self.cores)
        return total_util / len(self.cores)

