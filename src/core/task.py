import random

class Task:
    def __init__(self, period, execution, deadline=None, criticality=None):
        self.period = period
        self.execution = execution
        self.original_deadline = deadline if deadline is not None else period
        self.deadline = self.original_deadline
        self.utilization = execution / period
        self.criticality = criticality if criticality is not None else [0]
        self.critical_factor = max(self.criticality)
        self.r = 1.0

    def set_r(self, r_value):
        self.r = r_value
        self.deadline = self.original_deadline * r_value

    def get_task(self, state_num=None):
        critical = max(self.criticality) if state_num is None else self.criticality[state_num]
        return (self.period, self.execution, self.deadline, critical)

    def __str__(self):
        return f"Task(period={self.period}, execution={self.execution}, deadline={self.deadline}, " \
               f"original_deadline={self.original_deadline}, criticality={self.criticality}, r={self.r})"

    def __repr__(self):
        return self.__str__()


class TaskSet:
    def __init__(self, tasks):
        self.tasks = tasks

    def append(self, task):
        self.tasks.append(task)

    def get_tasks(self, state_num=None, sort=False, desc=True):
        task_list = [task.get_task(state_num) for task in self.tasks]
        if sort:
            task_list.sort(key=lambda x: x[1] / x[0], reverse=desc)
        return task_list

    def assign_new_criticality(self, num_states):
        for task in self.tasks:
            if task.critical_factor == 1:
                task.criticality = [1 if random.random() < 0.2 else 0 for _ in range(num_states)]
                if max(task.criticality) == 0:
                    task.criticality[random.randint(0, num_states - 1)] = 1
            else:
                task.criticality = [0 for _ in range(num_states)]

    def __iter__(self):
        return iter(self.tasks)

    def __len__(self):
        return len(self.tasks)

    def __add__(self, other):
        if not isinstance(other, TaskSet):
            raise TypeError("Only TaskSet instances can be added.")
        return TaskSet(self.tasks + other.tasks)

    def __str__(self):
        return "TaskSet:\n{}".format(self.tasks)

    def __repr__(self):
        return self.__str__()
