import json
import itertools
import time
from generator.generator import generate_tasksets
from core.numtask import get_num_schedulable_tasks
from logger.logger import Logger
from core.task import TaskSet
import copy

def print_progress(current, total, start_time, bar_length=40):
    percent = 100.0 * current / total
    filled_length = int(bar_length * current // total)
    bar = '█' * filled_length + '-' * (bar_length - filled_length)

    elapsed_time = time.time() - start_time
    elapsed_min = int(elapsed_time // 60)
    elapsed_sec = int(elapsed_time % 60)

    print(f'\rProgress: |{bar}| {percent:.1f}% ({current}/{total}) | time(s): {elapsed_min:02d}:{elapsed_sec:02d}', end='\r')


def exp(cfg, tasks, total_tasks, current_counter, start_time):
    """
    단일 cfg를 받아 실험 수행
    """
    # 실험할 정책 조합
    experiments = [
        # ("only_lockstep", None, "worstfit", "reservation"),
        # ("only_lockstep", None, "bestfit", "reservation"),
        # ("dynamic_switch", "iterative", "worstfit", "reservation"),
        ("dynamic_switch", "iterative", "bestfit", "reservation"),
        # ("dynamic_switch", "iterative", "worstfit", "drop_optimal"),
        # ("dynamic_switch", "iterative", "bestfit", "drop_optimal"),
        # ("dynamic_switch", "iterative", "ours", "drop_optimal"),
    ]

    logger = Logger(
        cfg,
        filepath=cfg["log_path"],
        log_params=['num_states', 'critical_prob', 'num_tasks', 'task_max_utilization'],
        experiments=experiments
    )

    for taskset in tasks:
        taskset.assign_new_criticality(cfg['num_states'])

        nc_split_constant = cfg.get('nc_split_constant', 10)

        row_result = []
        for lockstep_mode, bind_policy, allocation_policy, fault_handling in experiments:
            copied_taskset = TaskSet(copy.deepcopy(taskset.tasks))

            num_lockstep_core = cfg.get('num_core', 8) // 2
            drop_static_r = cfg.get('drop_static_r', 0.7)

            schedulable_num, core_manager = get_num_schedulable_tasks(
                copied_taskset,
                num_lockstep_core,
                lockstep_mode=lockstep_mode,
                bind_policy=bind_policy,
                allocation_policy=allocation_policy,
                fault_handling=fault_handling if fault_handling else "reservation",
                drop_static_r=drop_static_r,
                nc_split_constant=nc_split_constant
            )

            avg_r = core_manager.get_average_r() if core_manager else 1.0
            avg_util = core_manager.get_average_utilization() if core_manager else 0.0

            row_result.append(f"{schedulable_num},{avg_r:.4f},{avg_util:.4f}")

        logger.write(','.join(row_result))

        # 진행도 출력
        current_counter[0] += 1
        print_progress(current_counter[0], total_tasks, start_time)

def generate_cfg_variants(base_cfg):
    """
    critical_prob_list, num_states_list를 조합하여 cfg variant 생성
    """
    list_keys = ['critical_prob_list', 'num_states_list']
    keys = []
    values = []

    for k in list_keys:
        if k in base_cfg:
            keys.append(k)
            values.append(base_cfg[k])

    combinations = list(itertools.product(*values))
    variants = []

    for combo in combinations:
        cfg_copy = base_cfg.copy()
        for k, val in zip(keys, combo):
            if k == 'critical_prob_list':
                cfg_copy['critical_prob'] = val
            elif k == 'num_states_list':
                cfg_copy['num_states'] = val
        variants.append(cfg_copy)

    return variants

def run_exp(base_cfg):
    cfg_variants = generate_cfg_variants(base_cfg)
    total_tasks = len(cfg_variants) * base_cfg['num_task_sets']
    current_counter = [0]
    
    start_time = time.time()  # <== 여기서 시작 시간 저장

    for cfg in cfg_variants:
        tasks = generate_tasksets(cfg)
        exp(cfg, tasks, total_tasks, current_counter, start_time)

    print()  # 마지막 줄 내려주기

def main():
    with open('cfg/exp_numtask_cfg.json', 'r') as f:
        base_cfg = json.load(f)
    
    run_exp(base_cfg)

if __name__ == "__main__":
    main()
