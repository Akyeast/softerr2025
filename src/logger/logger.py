import json
import os

def make_label(lockstep_mode, bind_policy, allocation_policy, fault_handling):
    """
    실험 조합을 축약한 라벨로 변환
    """
    lockstep_map = {
        "only_lockstep": "OL",
        "dynamic_switch": "DS"
    }
    bind_map = {
        None: "OL",
        "sort": "SO",
        "iterative": "IT"
    }
    allocation_map = {
        "worstfit": "WF",
        "bestfit": "BF",
        "ours": "OURS",
        "oursplus": "OURSP"
    }
    fault_handling_map = {
        "reservation": "RES",
        "drop_static": "DROP",
        "drop_optimal": "DROPO"
    }

    lm = lockstep_map.get(lockstep_mode, "UNK")
    bp = bind_map.get(bind_policy, "UNK")
    ap = allocation_map.get(allocation_policy, allocation_policy.upper())
    fh = fault_handling_map.get(fault_handling, "RES") if fault_handling else "RES"

    return f"{lm}-{bp}-{ap}-{fh}"

class Logger:
    def __init__(self, params, filepath='', log_params=[], experiments=None):
        """
        Logger 객체 생성
        - params: cfg dictionary
        - filepath: 저장할 폴더 경로
        - log_params: 파일명에 포함할 cfg 항목 목록
        - experiments: (optional) 실험 조합 리스트. 있으면 첫줄에 Label 작성
        """
        self.level = 'high'  # 출력 여부: 현재는 항상 high
        self.experiments = experiments

        # 기본 output path 설정
        if filepath == '':
            with open('cfg/logger_cfg.json', 'r') as f:
                cfg = json.load(f)
            filepath = cfg['output_path']

        if not os.path.exists(filepath):
            os.makedirs(filepath)

        # 파일 경로 설정
        if len(log_params) == 0:
            filename = '&'.join(f"{k}={v}" for k, v in sorted(params.items()))
        else:
            filtered = {k: v for k, v in params.items() if k in log_params}
            filename = '&'.join(f"{k}={v}" for k, v in sorted(filtered.items()))
        self.filepath = os.path.join(filepath, filename + '.txt')

        # 파일 초기화 및 헤더 작성
        with open(self.filepath, 'w') as f:
            if self.experiments:
                labels = [make_label(*exp) for exp in self.experiments]
                f.write(','.join(labels) + '\n')

    def write(self, content):
        """
        실험 결과 한 줄 기록
        """
        with open(self.filepath, 'a') as f:
            f.write(content + '\n')

    def print(self, content):
        """
        실험 도중 콘솔 출력 (level이 'low'일 때만 출력)
        """
        if self.level == 'low':
            print(content)
