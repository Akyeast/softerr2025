import json
import time
import copy
from generator.generator import generate_tasksets
from core.task import TaskSet
from core.sched_policy import is_schedulable
from logger.logger import Logger, make_label


def print_progress(current, total, start_time, bar_length=40):
    percent = 100.0 * current / total
    filled_length = int(bar_length * current // total)
    bar = '█' * filled_length + '-' * (bar_length - filled_length)

    elapsed = time.time() - start_time
    minutes = int(elapsed // 60)
    seconds = int(elapsed % 60)

    print(f'\rProgress: |{bar}| {percent:.1f}% ({current}/{total}) | time: {minutes:02d}:{seconds:02d}', end='\r')


def exp_util(cfg, total_steps, current_step, start_time):
    experiments = [
        # ("only_lockstep", None, "worstfit", "reservation"),
        ("only_lockstep", None, "bestfit", "reservation"),
        # ("dynamic_switch", "iterative", "worstfit", "reservation"),
        ("dynamic_switch", "iterative", "bestfit", "reservation"),
        # ("dynamic_switch", "iterative", "worstfit", "drop_optimal"),
        # ("dynamic_switch", "iterative", "bestfit", "drop_optimal"),
        ("dynamic_switch", "iterative", "ours", "drop_optimal"),
    ]

    logger = Logger(
        cfg,
        filepath=cfg["log_path"],
        log_params=['num_states', 'critical_prob', 'task_max_utilization', 'utilization_step', 'num_core'],
        experiments=experiments
    )

    for utilization in cfg["utilization_list"]:
        sched_result = {make_label(*exp): [] for exp in experiments}
        gen_cfg = cfg.copy()
        gen_cfg["task_set_utilization"] = utilization
        tasks = generate_tasksets(gen_cfg)
        for taskset in tasks:
            taskset.assign_new_criticality(cfg["num_states"])

            for exp in experiments:
                label = make_label(*exp)
                copied_taskset = TaskSet(copy.deepcopy(taskset.tasks))
                num_lockstep_core = cfg.get('num_core', 8) // 2
                drop_static_r = cfg.get('drop_static_r', 0.7)
                # print(f'is schedulable?')
                schedulable = is_schedulable(
                    copied_taskset,
                    num_cores=num_lockstep_core,
                    lockstep_mode=exp[0],
                    bind_policy=exp[1],
                    allocation_policy=exp[2],
                    fault_handling=exp[3],
                    drop_static_r=drop_static_r,
                    nc_split_constant=cfg.get("nc_split_constant", 10)
                )
                sched_result[label].append(1 if schedulable else 0)


        row_result = [
            f"{sum(sched_result[make_label(*exp)]) / len(sched_result[make_label(*exp)]):.4f}"
            for exp in experiments
        ]
        logger.write(','.join(row_result))
        print_progress(current_step[0], total_steps, start_time)
        current_step[0] += 1


def generate_utilization_range(cfg):
    step = cfg.get("utilization_step", 0.05)
    max_util = cfg.get("num_core", 8)
    return [round(i * step, 4) for i in range(1, int(max_util / step) + 1)]


def run_exp_util(cfg):
    cfg["utilization_list"] = generate_utilization_range(cfg)
    total_steps = len(cfg["utilization_list"]) * len(cfg["critical_prob_list"]) * len(cfg["num_states_list"])
    current_step = [0]
    start_time = time.time()

    for crit in cfg["critical_prob_list"]:
        for states in cfg["num_states_list"]:
            sub_cfg = cfg.copy()
            sub_cfg["critical_prob"] = crit
            sub_cfg["num_states"] = states
            exp_util(sub_cfg, total_steps, current_step, start_time)

    print()


def main():
    with open("cfg/exp_util_cfg.json", "r") as f:
        cfg = json.load(f)
    run_exp_util(cfg)


if __name__ == "__main__":
    main()
