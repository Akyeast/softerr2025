class LockstepTask:
    def __init__(self, task_a, task_b=None):
        self.task_a = task_a
        self.task_b = task_b

        if task_b is not None:
            self.period = min(task_a.period, task_b.period)
            self.execution = max(task_a.execution, task_b.execution)
            self.original_deadline = min(task_a.deadline, task_b.deadline)
            self.deadline = self.original_deadline
            self.criticality = [
                max(ca, cb) for ca, cb in zip(task_a.criticality, task_b.criticality)
            ]
        else:
            self.period = task_a.period
            self.execution = task_a.execution
            self.original_deadline = task_a.deadline
            self.deadline = self.original_deadline
            self.criticality = task_a.criticality.copy()

        self.utilization = self.execution / self.period
        self.critical_factor = max(self.criticality)
        self.original_tasks = (task_a, task_b) if task_b else (task_a,)
        self.r = 1.0

    def set_r(self, r_value):
        self.r = r_value
        self.deadline = self.original_deadline * r_value

    def get_task(self, state_num=None):
        critical = max(self.criticality) if state_num is None else self.criticality[state_num]
        return (self.period, self.execution, self.deadline, critical)

    def __str__(self):
        if self.task_b:
            return f"LockstepTask({self.task_a}, {self.task_b})"
        return f"LockstepTask({self.task_a})"

    def __repr__(self):
        return self.__str__()


class LockstepTaskSet:
    def __init__(self, lockstep_tasks):
        self.tasks = lockstep_tasks

    def append(self, task):
        self.tasks.append(task)

    def get_tasks(self, state_num=None, sort=False, desc=True):
        task_list = [task.get_task(state_num) for task in self.tasks]
        if sort:
            task_list.sort(key=lambda x: x[1] / x[0], reverse=desc)
        return task_list

    def __iter__(self):
        return iter(self.tasks)

    def __len__(self):
        return len(self.tasks)

    def __add__(self, other):
        if not isinstance(other, LockstepTaskSet):
            raise TypeError("Only LockstepTaskSet instances can be added.")
        return LockstepTaskSet(self.tasks + other.tasks)

    def __str__(self):
        return "LockstepTaskSet:\n{}".format(self.tasks)

    def __repr__(self):
        return self.__str__()
