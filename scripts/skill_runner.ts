import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
