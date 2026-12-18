#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="456"
SKILL_SLUG="aia-meeting-transcript-action-tracker"
REPO_URL="https://github.com/vbc-official/aia-meeting-transcript-action-tracker.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "File ghi âm/video hoặc Transcript thô" "Định dạng mp3, m4a, wav, mp4 từ Google Meet/Zoom/máy ghi âm hoặc file text từ công cụ họp."
  printf '  - %s: %s\n' "Từ điển thuật ngữ & Danh sách thành viên" "Tên viết tắt nội bộ, tên sản phẩm, mã dự án và danh sách họ tên + email/user ID của người tham dự."
  printf '  - %s: %s\n' "Mẫu biên bản họp chuẩn của công ty" "Cấu trúc các mục cần xuất ra (Tóm tắt điều hành, Quyết định, Rủi ro, Action Items)."
  printf '  - %s: %s\n' "Hệ thống lưu trữ & Quản lý công việc đích" "Notion Database, Jira, ClickUp, Asana hoặc Google Docs + Google Sheets."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Pipeline chuyển đổi Audio/Video -> Transcript có gắn nhãn người nói và timestamp."
  printf '%s\n' "2. [ ] Prompt trích xuất JSON gồm 3 khối: Decisions, Open Questions, Action Items."
  printf '%s\n' "3. [ ] Tích hợp đẩy tự động sang Notion/ClickUp/Jira kèm bước duyệt nhanh (Human Approval)."
  printf '%s\n' "4. [ ] Mẫu biên bản họp chuẩn lưu trữ và tìm kiếm được theo dự án."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
