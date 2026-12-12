"""Real endpoint smoke run; synthetic candidate is never promoted to submission."""
from pathlib import Path
import json
import os
import shutil
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'src'))
from client import VLMClient
from lab25.io_utils import read_jsonl, write_jsonl, image_size, sha256_file
from lab25.pipeline import run_split
from lab25.overlay import draw_overlay
from lab25.geometry import iou
from run_lab import load_converter
from review_main import verified_traces

HERE = Path(__file__).resolve().parent
SUB = HERE / 'candidate'


def main():
    # Read credentials locally; never print them or copy .env into the experiment.
    for line in (ROOT / '.env').read_text(encoding='utf-8-sig').splitlines():
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            key, value = line.removeprefix('export ').split('=', 1)
            if key.strip() in ('VLM_BASE_URL', 'VLM_API_KEY', 'LAB25_MODEL', 'VLM_TIMEOUT'):
                os.environ[key.strip()] = value.strip().strip('\"').strip("'")
    os.environ['VLM_TIMEOUT'] = '60'
    SUB.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / 'submission/converter.py', SUB / 'converter.py')
    gold = [g for g in read_jsonl(ROOT / 'submission/gold.jsonl') if g['split'] == 'main']
    for g in gold:
        dest = SUB / g['file']
        dest.parent.mkdir(parents=True, exist_ok=True)
        src = ROOT / 'submission' / g['file']
        if g['image_id'] == 'pod_01':
            src = HERE / 'candidate/images/main/pod_01.png'
            g.update(has_handwriting=False, gold_box_norm1000=[130, 770, 420, 940],
                     evidence_hint='the recipient signature and delivery acknowledgment',
                     notes='Synthetic imagegen edit of user-signed screenshot; AI acknowledgment. Signature-region gold is provisional agent annotation, not independent B annotation. Smoke test only; not eligible authentic handwriting evidence.')
        if src.resolve() != dest.resolve():
            shutil.copy2(src, dest)
        g['width'], g['height'] = image_size(dest)
        g['sha256'] = sha256_file(dest)
    write_jsonl(SUB / 'gold.jsonl', gold)
    try:
        predictions = run_split(VLMClient(SUB / 'raw_traces.jsonl'), SUB, load_converter(SUB), ['main'], 'baseline')
    except Exception as exc:
        # SDK errors may contain request details; keep credentials out of logs.
        (HERE / 'run_status.json').write_text(json.dumps({'status': 'endpoint_failed', 'error_type': type(exc).__name__, 'predictions_written': False}, indent=2), encoding='utf-8')
        print('Endpoint failed:', type(exc).__name__)
        return 1
    write_jsonl(SUB / 'predictions_main.jsonl', predictions)
    traces = verified_traces(SUB / 'raw_traces.jsonl')
    rows = []
    for p in predictions:
        g = next(g for g in gold if g['image_id'] == p['image_id'])
        assert traces[p['trace_id']]['image_sha256'] == g['sha256']
        score = iou(g['gold_box_norm1000'], p['box_norm1000'])
        rows.append({'image_id': p['image_id'], 'decision': p['decision'], 'iou_provisional': score, 'trace_id': p['trace_id'], 'latency_ms': p['latency_ms']})
        draw_overlay(SUB / g['file'], g['gold_box_norm1000'], p['box_norm1000'], SUB / 'overlays' / (p['image_id'] + '.png'), caption=p['image_id'] + ': smoke test; POD gold provisional')
    (HERE / 'run_status.json').write_text(json.dumps({'status': 'completed', 'trace_chain_valid': True, 'rows': rows}, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
