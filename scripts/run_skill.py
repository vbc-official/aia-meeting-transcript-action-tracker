#!/usr/bin/env python3
"""Python runner and input validator for aia-meeting-transcript-action-tracker."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "456",
  "slug": "aia-meeting-transcript-action-tracker",
  "title": "Chuyển bản ghi âm cuộc họp thành biên bản và danh sách việc cần làm",
  "description": "Xây dựng quy trình tự động chuyển bản ghi âm/video cuộc họp tiếng Việt hoặc song ngữ thành văn bản chuẩn xác, tách người nói, tóm tắt quyết định quan trọng và đẩy danh sách đầu việc (Action Items) có người phụ trách và hạn chót lên Notion/Jira/ClickUp.",
  "category": "AI Agent, Tự động hóa & BI Dữ liệu",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "File ghi âm/video hoặc Transcript thô",
      "detail": "Định dạng mp3, m4a, wav, mp4 từ Google Meet/Zoom/máy ghi âm hoặc file text từ công cụ họp."
    },
    {
      "field": "Từ điển thuật ngữ & Danh sách thành viên",
      "detail": "Tên viết tắt nội bộ, tên sản phẩm, mã dự án và danh sách họ tên + email/user ID của người tham dự."
    },
    {
      "field": "Mẫu biên bản họp chuẩn của công ty",
      "detail": "Cấu trúc các mục cần xuất ra (Tóm tắt điều hành, Quyết định, Rủi ro, Action Items)."
    },
    {
      "field": "Hệ thống lưu trữ & Quản lý công việc đích",
      "detail": "Notion Database, Jira, ClickUp, Asana hoặc Google Docs + Google Sheets."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Tiền xử lý âm thanh và nhận dạng giọng nói (ASR) kèm từ điển riêng",
      "actions": [
        "Tách audio (nếu đầu vào là video mp4) và chuẩn hóa chất lượng âm thanh trước khi đưa vào mô hình chuyển giọng nói thành văn bản (Whisper/Deepgram/AssemblyAI).",
        "Truyền danh sách từ khóa chuyên ngành, tên riêng nhân sự vào prompt/vocabulary của ASR để giảm lỗi nghe nhầm tiếng Việt pha tiếng Anh."
      ]
    },
    {
      "stepTitle": "Phân tách người nói (Diarization) và làm sạch hội thoại",
      "actions": [
        "Ánh xạ nhãn Speaker_01, Speaker_02 sang tên thành viên thực tế dựa trên danh sách người tham dự hoặc câu chào đầu cuộc họp.",
        "Loại bỏ các từ đệm dư thừa nhưng giữ nguyên mốc thời gian (timestamp) ở các đoạn tranh luận quan trọng."
      ]
    },
    {
      "stepTitle": "Trích xuất Quyết định và Action Items theo cấu trúc JSON",
      "actions": [
        "Dùng LLM phân tích transcript theo từng chủ đề, trích xuất riêng: (1) Các quyết định đã thống nhất, (2) Câu hỏi mở chưa chốt, (3) Danh sách Action Items.",
        "Mỗi Action Item bắt buộc có: Mô tả việc cụ thể, Người chịu trách nhiệm chính (Owner), Deadline chuẩn hóa YYYY-MM-DD (nếu không nói rõ thì ghi 'Chưa chốt hạn') và Mức ưu tiên."
      ]
    },
    {
      "stepTitle": "Kiểm duyệt nhanh và đồng bộ lên Notion / ClickUp / Jira",
      "actions": [
        "Gửi bản nháp biên bản kèm danh sách Action Items vào kênh Slack/Telegram cho Chủ trì cuộc họp duyệt trong 1 click (hoặc chỉnh sửa nhanh).",
        "Sau khi xác nhận, tự động tạo trang biên bản trên Notion/Docs và đẩy từng Action Item thành Task gắn đúng Assignee."
      ]
    },
    {
      "stepTitle": "Gửi tóm tắt cho người tham dự và nhắc việc trước hạn",
      "actions": [
        "Gửi email/tin nhắn tóm tắt biên bản kèm link trang lưu trữ cho toàn bộ thành viên cuộc họp.",
        "Thiết lập nhắc nhở tự động trước hạn chót 24 giờ cho các đầu việc chưa hoàn thành."
      ]
    }
  ],
  "rules": [
    "Tiêu chuẩn một Action Item hợp lệ = Động từ hành động + Kết quả đo được + 1 Owner duy nhất + Deadline cụ thể.",
    "Quy tắc phân biệt Thảo luận vs Quyết định: Chỉ ghi vào mục Quyết định khi có sự chốt hạ rõ ràng của người có thẩm quyền; các ý kiến đề xuất chỉ ghi ở phần Thảo luận.",
    "Quy tắc bảo mật file ghi âm: Xóa hoặc chuyển file ghi âm thô vào kho lưu trữ hạn chế quyền sau khi đã xuất biên bản hoàn chỉnh (nếu chứa thông tin nhạy cảm)."
  ],
  "pitfalls": [
    "Không cung cấp danh sách tên nhân viên và thuật ngữ chuyên ngành khiến AI phiên âm sai tên dự án và giao nhầm người.",
    "Bơm thẳng toàn bộ câu nói bâng quơ trong cuộc họp thành Task trên Jira/ClickUp gây rác bảng công việc.",
    "Để LLM tự suy diễn ngày hoàn thành khi trong cuộc họp chỉ nói chung chung 'tuần sau làm nhé' mà không đánh dấu là 'Cần xác nhận lại deadline'."
  ],
  "checklist": [
    "Pipeline chuyển đổi Audio/Video -> Transcript có gắn nhãn người nói và timestamp.",
    "Prompt trích xuất JSON gồm 3 khối: Decisions, Open Questions, Action Items.",
    "Tích hợp đẩy tự động sang Notion/ClickUp/Jira kèm bước duyệt nhanh (Human Approval).",
    "Mẫu biên bản họp chuẩn lưu trữ và tìm kiếm được theo dự án."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
