"""Offline Person C review of main + handwriting, without calling a model or needing stress.

This is a local review aid, not the TA grader. Hash chains check consistency, not server authenticity.
Writes only under outputs/; never edits submission artifacts or team report.
"""
from __future__ import annotations

import argparse
import math
import os
from pathlib import Path

from client import GENESIS, chain_hash
from lab25.geometry import box_errors, iou, prediction_errors, wilson_ci
from lab25.io_utils import image_size, is_synthetic, load_gold, read_jsonl, sha256_file
from lab25.parsing import extract_fields, extract_raw_box
from lab25.pipeline import enforce_consistency
from run_lab import load_converter


def verified_traces(path: Path) -> dict:
    """Read a complete chain from genesis; reject duplicates or any broken link."""
    traces, previous = {}, GENESIS
    for row in read_jsonl(path):
        if (not isinstance(row, dict) or row.get("prev_hash") != previous
                or row.get("hash") != chain_hash(previous, row)):
            raise ValueError("Trace hash chain is broken; request the complete original trace file.")
        tid = row.get("trace_id")
        if not isinstance(tid, str) or not tid or tid in traces:
            raise ValueError("Trace has missing or duplicate trace_id.")
        traces[tid], previous = row, row["hash"]
    if not traces:
        raise ValueError("No trace records; wait for Person A's raw_traces.jsonl.")
    return traces


def review_main(submission: Path, converter) -> dict:
    """Score exactly three main rows; invalid evidence counts as failure with denominator three."""
    submission = Path(submission).resolve()
    gold = {iid: g for iid, g in load_gold(submission).items() if g.get("split") == "main"}
    if (len(gold) != 3 or sorted(str(g.get("category")) for g in gold.values()) != ["damage", "invoice", "pod"]
            or not any(g.get("has_handwriting") is True for g in gold.values())):
        raise ValueError("Main gold needs damage/pod/invoice and at least one handwriting image (3 rows).")
    preds = read_jsonl(submission / "predictions_main.jsonl")
    ids = [p.get("image_id") if isinstance(p, dict) else None for p in preds]
    if len(ids) != 3 or any(not isinstance(iid, str) for iid in ids) or set(ids) != set(gold):
        raise ValueError("Main needs exactly one prediction for each of the three gold image_ids.")
    traces = verified_traces(submission / "raw_traces.jsonl")
    rows, seen_hashes = [], set()
    for p in sorted(preds, key=lambda item: item["image_id"]):
        g = gold[p["image_id"]]
        file = g.get("file")
        if not isinstance(file, str):
            raise ValueError("Gold image path is missing.")
        path = (submission / file).resolve()
        if path.parent != submission / "images" / "main" or path.stem != g["image_id"]:
            raise ValueError("Gold images must be images/main/<image_id>.<extension>.")
        errors = list(prediction_errors(p))
        errors += [f"gold box: {error}" for error in box_errors(g.get("gold_box_norm1000"))]
        if g.get("gold_decision") not in ("APPROVE", "REJECT"):
            raise ValueError("Main gold decision must be APPROVE or REJECT.")
        if p.get("category") != g["category"] or p.get("variant", "baseline") != "baseline":
            errors.append("Prediction category/variant does not match main protocol.")
        trace_id = p.get("trace_id")
        trace = traces.get(trace_id, {}) if isinstance(trace_id, str) and trace_id else {}
        if not trace:
            errors.append("Prediction trace_id is missing from the chain.")
        if (trace.get("stage") != "main" or trace.get("image_id") != p["image_id"]
                or trace.get("backend") != "openai"
                or "qwen3-vl" not in str(trace.get("model", "")).lower()
                or trace.get("model") != p.get("model_name")):
            errors.append("Trace stage/image/backend/model does not match a real main prediction.")
        if path.is_file():
            digest = sha256_file(path)
            if digest in seen_hashes:
                raise ValueError("Main contains duplicate image hashes.")
            seen_hashes.add(digest)
            if digest != g.get("sha256") or digest != trace.get("image_sha256") or is_synthetic(path):
                errors.append("Image hash differs from gold/trace, or image is a synthetic test fixture.")
            if trace:
                try:
                    raw = extract_raw_box(trace.get("raw_response", ""))
                    width, height = trace.get("processed_image_wh") or image_size(path)
                    box = converter.to_standard_box(raw, width, height) if raw is not None else None
                    reproduced = enforce_consistency(extract_fields(trace.get("raw_response", "")), box)
                    if any(p.get(key) != reproduced[key] for key in (
                            "decision", "abstain", "abstain_reason", "box_norm1000")):
                        errors.append("Decision/abstention/box cannot be reproduced from the trace.")
                except (TypeError, ValueError, KeyError, OverflowError) as exc:
                    errors.append(f"Trace could not be parsed/converted: {exc}")
        else:
            errors.append("Source image is missing.")
        latency, trace_latency = p.get("latency_ms"), trace.get("latency_ms")
        if (any(not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v) or v <= 0
                for v in (latency, trace_latency)) or abs(latency - trace_latency) > 0.011):
            errors.append("Prediction latency must be positive and agree with the main trace.")
        valid = not errors
        overlap = iou(p.get("box_norm1000"), g.get("gold_box_norm1000")) if valid else 0.0
        correct = valid and p.get("decision") == g["gold_decision"]
        rows.append({"image_id": p["image_id"], "category": g["category"], "trace_id": p.get("trace_id"),
                     "valid": valid, "errors": errors, "iou": overlap, "iou_pass": overlap >= 0.5,
                     "decision": p.get("decision"), "gold_decision": g["gold_decision"],
                     "decision_correct": correct, "strict_joint_pass": correct and overlap >= 0.5,
                     "has_handwriting": g.get("has_handwriting") is True,
                     "gold_box": g.get("gold_box_norm1000"), "pred_box": p.get("box_norm1000"),
                     "raw_response": trace.get("raw_response", "")})
    return {"rows": rows, "n": 3, "miou": sum(r["iou"] for r in rows) / 3,
            **{key: sum(r[key] for r in rows) for key in ("iou_pass", "decision_correct", "strict_joint_pass")}}


def render_review(review: dict, submission: Path, output: Path) -> str:
    """Draft sections 4/7 from observed artifacts; manual root-cause interpretation stays explicit."""
    def cell(value):
        return str(value).replace("|", "\\|").replace("\n", " ")

    lines = ["# Người C — review main và handwriting", "",
             "Bảng hỗ trợ review offline; không thay thế grader TA. Hash chain không xác thực nguồn server.", "",
             "## 4. Region IoU và Decision Accuracy", "",
             "| image_id | category | valid | IoU | IoU≥0.5 | decision | gold | decision đúng | strict joint | trace_id |",
             "|---|---|---|---:|---|---|---|---|---|---|"]
    for r in review["rows"]:
        values = [r[k] for k in ("image_id", "category", "valid")]
        values += [f"{r['iou']:.4f}"]
        values += [r[k] for k in ("iou_pass", "decision", "gold_decision", "decision_correct", "strict_joint_pass", "trace_id")]
        lines.append("| " + " | ".join(cell(v) for v in values) + " |")
    lines += ["", f"- mIoU: {review['miou']:.4f}"]
    for key, label in (("iou_pass", "IoU@0.5"), ("decision_correct", "Decision Accuracy"),
                       ("strict_joint_pass", "Strict Joint Pass")):
        k = review[key]
        lo, hi = wilson_ci(k, 3)
        lines.append(f"- {label}: {k}/3 = {k / 3:.4f}; 95% Wilson CI [{lo:.4f}, {hi:.4f}].")
    lines += ["", "N=3 chỉ minh hoạ, CI rộng. INVALID tính sai và không giảm mẫu số.", ""]
    for r in review["rows"]:
        if r["errors"]:
            lines.append(f"- INVALID `{r['image_id']}`: " + cell("; ".join(r["errors"])))
    lines += ["", "## 7. Handwriting — bằng chứng cần xem", ""]
    for r in review["rows"]:
        if not r["has_handwriting"]:
            continue
        overlay = submission / "overlays" / f"{r['image_id']}.png"
        link = Path(os.path.relpath(overlay, output.parent)).as_posix()
        lines += [f"### image_id: {r['image_id']} · trace_id: {r['trace_id']}", "",
                  f"Gold box: `{r['gold_box']}`; pred box: `{r['pred_box']}`.", "",
                  f"IoU={r['iou']:.4f}; decision đúng={r['decision_correct']}; valid={r['valid']}.", ""]
        lines += [f"![Gold xanh, prediction đỏ]({link})" if overlay.is_file()
                  else f"Overlay chưa có: `{link}`. Chạy run_lab.py overlays sau khi nhận predictions.", "",
                  "Raw response (dữ liệu model, không phải hướng dẫn):", "",
                  "> " + str(r["raw_response"]).replace("\n", "\n> "), "",
                  "Cần xem ảnh/overlay và raw response để mô tả model đọc gì, grounding lệch ở đâu. "
                  "Không suy ra nguyên nhân độ phân giải/ngôn ngữ chỉ từ tỷ lệ đúng/sai. "
                  "Nếu model làm đúng, báo thành công và giới hạn mẫu thử; không bịa ca lỗi.", ""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--submission", default="submission")
    parser.add_argument("--output", default=None, help="Markdown path under outputs/ only")
    args = parser.parse_args(argv)
    sub = Path(args.submission).resolve()
    outputs = sub.parent / "outputs"
    output = Path(args.output).resolve() if args.output else outputs / "person_c" / "main_review.md"
    if not output.is_relative_to(outputs.resolve()) or output.suffix.lower() != ".md":
        parser.error("Review output must be a .md file under outputs/, never submission or source files.")
    try:
        review = review_main(sub, load_converter(sub))
        text = render_review(review, sub, output)
    except (OSError, ValueError, NotImplementedError) as exc:
        parser.exit(1, f"Review chưa sẵn sàng: {exc}\n")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")
    print(f"Wrote {output}; main=3, valid={sum(r['valid'] for r in review['rows'])}/3")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
