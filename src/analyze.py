"""Validate raw benchmark rows, summarize comparable runs and export figures/report."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import statistics

from .output import csv_text


def summarize(rows):
    groups = defaultdict(list)
    seen = set()
    for row in rows:
        if row['run_id'] in seen or not row['correctness_verified']:
            raise ValueError('Duplicate run ID or unverified result')
        seen.add(row['run_id'])
        if row['phase'] not in ('warmup', 'measured'):
            raise ValueError('Unknown phase')
        groups[row['config_id']].append(row)
    summaries = []
    for key, group in groups.items():
        measured = [r for r in group if r['phase'] == 'measured']
        warmup = [r for r in group if r['phase'] == 'warmup']
        if len(measured) != 7 or len(warmup) != 3:
            raise ValueError(f'{key}: require 3 warmup and 7 measured rows')
        for phase_rows in (measured, warmup):
            if sorted(r['repeat'] for r in phase_rows) != list(range(len(phase_rows))):
                raise ValueError('Repeated/missing repetition number')
        first = measured[0]
        for row in group:
            for name in ('input_sha256', 'candidate_count', 'mode', 'target_hex', 'local_size', 'batch_size', 'commit_sha', 'expected_index', 'candidates_examined'):
                if row[name] != first[name]:
                    raise ValueError(f'Inconsistent {name} in {key}')
            if row['match_index'] != row['expected_index'] or row['found'] != (row['expected_index'] is not None):
                raise ValueError('Incorrect target result')
            expected = row['expected_index']
            n, batch = row['candidate_count'], row['batch_size']
            examined = n if row['mode'] == 'full' or expected is None else min(n, (expected//batch+1)*batch)
            if row['candidates_examined'] != examined:
                raise ValueError('Incorrect number of candidates examined')
            if row['timing']['end_to_end_includes_setup']:
                raise ValueError('Benchmark scope unexpectedly includes setup')
        summary = {name: first[name] for name in ('config_id', 'family', 'dataset', 'candidate_count', 'mode', 'batch_size', 'local_size', 'target_position', 'candidates_examined', 'input_sha256', 'target_hex')}
        summary['measured_runs'] = len(measured)
        for metric in ('search_ms', 'kernel_ms', 'h2d_ms', 'd2h_ms', 'end_to_end_ms'):
            values = [r['timing'][metric] for r in measured]
            if any(value < 0 for value in values) or (metric == 'search_ms' and min(values) <= 0):
                raise ValueError('Invalid timing')
            summary.update({f'{metric}_median': statistics.median(values), f'{metric}_min': min(values), f'{metric}_max': max(values)})
        summary['throughput_candidates_s'] = summary['candidates_examined']/(summary['search_ms_median']/1000)
        summary['speedup_vs_family_baseline'] = None
        summaries.append(summary)
    for family, field, default in [('local', 'local_size', 128), ('batch', 'batch_size', 65536)]:
        members = [s for s in summaries if s['family'] == family]
        baseline = next((s for s in members if s[field] == default), None)
        if baseline:
            for member in members:
                if any(member[k] != baseline[k] for k in ('input_sha256', 'target_hex', 'mode', 'candidate_count', 'candidates_examined')):
                    raise ValueError('Speedup would compare different workloads')
                member['speedup_vs_family_baseline'] = baseline['search_ms_median']/member['search_ms_median']
    return sorted(summaries, key=lambda s: s['config_id'])


def analyze(directory):
    root = Path(directory)
    complete = json.loads((root/'completed.json').read_text(encoding='utf-8'))
    rows = [json.loads(line) for line in (root/'runs.jsonl').read_text(encoding='utf-8').splitlines()]
    if len(rows) != complete['completed_runs'] or len(rows) != len(complete['configs'])*10:
        raise ValueError('Incomplete benchmark matrix')
    summaries = summarize(rows)
    if {s['config_id'] for s in summaries} != {c['config_id'] for c in complete['configs']}:
        raise ValueError('Config set does not match plan')
    (root/'summary.json').write_text(json.dumps(summaries, indent=2), encoding='utf-8')
    (root/'summary.csv').write_text(csv_text(summaries), encoding='utf-8', newline='\n')
    # Import plotting only when exporting; CLI/GPU runtime do not depend on matplotlib.
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'figure.dpi': 150, 'font.size': 10})
    scale = sorted((s for s in summaries if s['family'] == 'scale'), key=lambda s: s['candidate_count'])
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout='constrained')
    axes[0].plot([s['candidate_count'] for s in scale], [s['search_ms_median'] for s in scale], 'o-', label='search wall-clock')
    axes[0].plot([s['candidate_count'] for s in scale], [s['kernel_ms_median'] for s in scale], 's--', label='kernel event')
    axes[0].set(xscale='log', yscale='log', xlabel='Candidates N', ylabel='Median time (ms)', title='Full scan: different timing scopes')
    axes[0].legend()
    axes[1].plot([s['candidate_count'] for s in scale], [s['throughput_candidates_s'] for s in scale], 'o-')
    axes[1].set(xscale='log', xlabel='Candidates N', ylabel='Candidates/s (search scope)', title='Full scan throughput')
    for ax in axes:
        ax.grid(alpha=.25)
    fig.savefig(root/'scaling.png'); fig.savefig(root/'scaling.svg'); plt.close(fig)
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), layout='constrained')
    for ax, family, field, title in zip(axes, ('local', 'batch', 'length'), ('local_size', 'batch_size', 'dataset'),
                                      ('Local size', 'Batch size', 'Candidate length')):
        members = sorted((s for s in summaries if s['family'] == family), key=lambda s: int(s[field].replace('fixed', '')) if field == 'dataset' else s[field])
        medians = [s['search_ms_median'] for s in members]
        errors = [[s['search_ms_median']-s['search_ms_min'] for s in members], [s['search_ms_max']-s['search_ms_median'] for s in members]]
        ax.bar([str(s[field]).replace('fixed', '') for s in members], medians, yerr=errors, capsize=4)
        ax.set(xlabel=title, ylabel='Search median (ms), min/max', title=title+'; N=100,000')
    fig.savefig(root/'configuration.png'); fig.savefig(root/'configuration.svg'); plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout='constrained')
    for mode in ('full', 'early'):
        members = [next(s for s in summaries if s['family']=='position' and s['mode']==mode and s['target_position']==p) for p in ('first','middle','last','absent')]
        axes[0].plot([s['target_position'] for s in members], [s['search_ms_median'] for s in members], 'o-', label=mode)
        axes[1].plot([s['target_position'] for s in members], [s['candidates_examined'] for s in members], 'o-', label=mode)
    axes[0].set(ylabel='Median search time (ms)', title='Search behavior, batch=16,384')
    axes[1].set(ylabel='Actual candidates examined', title='Work differs with early stopping')
    for ax in axes:
        ax.legend(); ax.grid(alpha=.25)
    fig.savefig(root/'positions.png'); fig.savefig(root/'positions.svg'); plt.close(fig)
    temps = [r['telemetry_after']['temperature_c'] for r in rows if r['telemetry_after']['temperature_c'] is not None]
    ac_states = [r[t]['ac_power'] for r in rows for t in ('telemetry_before','telemetry_after')]
    lines = ['# Báo cáo thực nghiệm phần GPU', '',
             'Codex triển khai và chạy thực nghiệm trong phạm vi phần GPU của Phan Huy Hoàng theo yêu cầu. Nguồn SHA-256: NIST FIPS 180-4; oracle độc lập hashlib. Không sử dụng dịch vụ đăng nhập hoặc dữ liệu tài khoản thực.', '',
             '## Bằng chứng tính đúng', '',
             f'{len(rows)} lượt (warmup + đo) đều đối chiếu đúng oracle. {len(summaries)} cấu hình, mỗi cấu hình 3 warmup và 7 lượt đo; warmup không vào thống kê. Kết quả kiểm thử trước đo được lưu riêng trong docs/evidence.', '',
             '## Môi trường và phạm vi', '',
             f'Commit: `{complete["commit_sha"]}`; working_tree_dirty={complete["working_tree_dirty"]}. GPU: {complete["device"]["name"]}, driver {complete["device"]["driver"]}. Setup session riêng: {complete["setup_ms"]:.3f} ms.', '',
             f'Nguồn AC được lấy mẫu trước/sau mọi lượt: tất cả True={all(v is True for v in ac_states)}; nhiệt độ sau lượt: {min(temps) if temps else None}–{max(temps) if temps else None} °C. Raw telemetry, power scheme và ứng dụng nền ở plan/completed JSON. Không đổi nguồn hay đóng ứng dụng nền, vì vậy kết quả chỉ phản ánh phiên máy này.', '',
             'search_ms gồm validation/đóng gói/cấp phát/truyền/tính/đọc/chọn/cleanup; end-to-end gồm đọc/checksum input và search trên session đã setup, không serialize. Setup không tính vào từng lượt. Cache OS giữ nguyên. Event kernel có phạm vi hẹp hơn search; không so trực tiếp hai phạm vi thành speedup.', '',
             '## Quét hết theo N', '', '| N | search ms (median/min/max) | kernel ms median | end-to-end ms median | candidates/s |', '|---:|---:|---:|---:|---:|']
    for s in scale:
        lines.append(f'| {s["candidate_count"]:,} | {s["search_ms_median"]:.3f} / {s["search_ms_min"]:.3f} / {s["search_ms_max"]:.3f} | {s["kernel_ms_median"]:.3f} | {s["end_to_end_ms_median"]:.3f} | {s["throughput_candidates_s"]:,.0f} |')
    lines += ['', '![Quy mô](scaling.png)', '', '## Cấu hình và giới hạn', '',
              '| Nhóm | Cấu hình | search ms median | Speedup so cơ sở cùng nhóm |', '|---|---|---:|---:|']
    for s in summaries:
        if s['family'] in ('local', 'batch', 'length'):
            speed = s['speedup_vs_family_baseline']
            lines.append(f'| {s["family"]} | {s["config_id"]} | {s["search_ms_median"]:.3f} | {speed:.3f} |' if speed is not None else f'| {s["family"]} | {s["config_id"]} | {s["search_ms_median"]:.3f} | — |')
    best_local = min((s for s in summaries if s['family']=='local'), key=lambda s:s['search_ms_median'])
    best_batch = min((s for s in summaries if s['family']=='batch'), key=lambda s:s['search_ms_median'])
    largest = scale[-1]
    kernel_ratio = largest['kernel_ms_median']/largest['search_ms_median']
    lines += ['', f'Trong các cấu hình đã đo tại N=100.000: local {best_local["local_size"]} có median thấp nhất trong nhóm local; batch {best_batch["batch_size"]} thấp nhất trong nhóm batch. Đây là hai phép thay đổi từng yếu tố, chưa chứng minh tổ hợp của hai giá trị là tối ưu. Các quy mô khác chỉ có cấu hình cơ sở, chưa có căn cứ đề xuất tối ưu riêng cho từng N.', '',
              f'Ở N lớn nhất, tỷ số median kernel/search là {kernel_ratio:.2%}; phần còn lại còn có validation/đóng gói/cấp phát/chờ và xử lý host. Không quy toàn bộ phần chênh thành truyền dữ liệu. Pha H2D/D2H và mọi phạm vi có số liệu đầy đủ trong summary.csv.', '',
              '![Cấu hình](configuration.png)', '', '## Dừng sớm', '',
              '![Vị trí mục tiêu](positions.png)', '',
              'Early chỉ dừng sau lô có khớp. Lô có thể tính cả ứng viên phía sau mục tiêu; candidates_examined được ghi đúng số thực đã xử lý. Không dùng tỷ lệ full/early làm speedup cùng khối lượng công việc.', '',
              '## Hạn chế và tái lập', '',
              'Dữ liệu tổng hợp ASCII 0–55 byte, một digest mục tiêu, một GPU và driver. Bộ sinh cùng seed chia sẻ prefix; đây không phải mẫu độc lập. SHA-256 thô không đại diện mọi cơ chế lưu mật khẩu. Không kết luận GPU nhanh hơn CPU vì không benchmark CPU. Bảy lượt đo cho mỗi cấu hình chưa thay thế nghiên cứu nhiều máy/nhiều phiên. Phép đo còn phụ thuộc nguồn, nhiệt độ và ứng dụng nền.', '',
              'Tái lập: cài requirements → python -m src.generate_data --output data (thư mục mới) → python -m src.verify_data data/manifest.json → python -m unittest discover -s tests -v → python -m src.benchmark --manifest data/manifest.json --output results/new-run --platform-index 0 --device-index 0 → python -m src.analyze results/new-run. Xác nhận lại device indices trước chạy.', '',
              'File công bố GitHub chỉ gồm code/config/tests theo .gitignore. Dữ liệu, manifest, báo cáo, hình và CSV/JSON kết quả giữ local. Checkpoint10 chưa thực hiện vì là mở rộng tùy chọn.']
    (root/'report.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    return {'configurations': len(summaries), 'runs': len(rows), 'report': str(root/'report.md')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory')
    args = parser.parse_args()
    print(json.dumps(analyze(args.directory)))


if __name__ == '__main__':
    main()
