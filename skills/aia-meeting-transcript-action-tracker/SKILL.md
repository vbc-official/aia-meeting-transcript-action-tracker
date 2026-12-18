---
name: aia-meeting-transcript-action-tracker
description: >-
  Kích hoạt khi: Các cuộc họp giao ban, họp dự án hoặc họp khách hàng kéo dài 60-90 phút nhưng sau đó không có biên bản rõ ràng, dẫn đến quên việc hoặc hiểu sai cam kết. Xây dựng quy trình tự động chuyển bản ghi âm/video cuộc họp tiếng Việt hoặc song ngữ thành văn bản chuẩn xác, tách người nói, tóm tắt quyết định quan trọng và đẩy danh sách đầu việc (Action Items) có người phụ trách và hạn chót lên Notion/Jira/ClickUp. Đầu ra: Pipeline chuyển đổi Audio/Video -> Transcript có gắn nhãn người nói và timestamp.
---

# Chuyển bản ghi âm cuộc họp thành biên bản và danh sách việc cần làm

> **Nhóm chuyên môn:** AI Agent, Tự động hóa & BI Dữ liệu | **Repository:** `vbc-official/aia-meeting-transcript-action-tracker`

## 1. Khi nào kích hoạt
- Các cuộc họp giao ban, họp dự án hoặc họp khách hàng kéo dài 60-90 phút nhưng sau đó không có biên bản rõ ràng, dẫn đến quên việc hoặc hiểu sai cam kết.
- Thư ký hoặc Project Manager mất nhiều thời gian nghe lại ghi âm để tóm tắt và tạo từng task trên công cụ quản lý dự án.
- Cần chuẩn hóa kho lưu trữ biên bản họp có thể tìm kiếm lại các quyết định cũ theo dự án và thời gian.

## 2. Căn cứ pháp lý & Chuẩn nghiệp vụ
- Nguyên tắc minh bạch và đồng thuận ghi âm: thông báo cho người tham gia trước khi ghi âm cuộc họp theo quy định bảo vệ dữ liệu cá nhân.
- Chuẩn biên bản họp hành động (Action-oriented Minutes): tách bạch 3 phần: Thông tin chung - Quyết định đã chốt (Decisions) - Đầu việc giao (Action Items: Ai làm - Làm gì - Khi nào xong).
- Quy trình Human Review trước khi tạo task hàng loạt nhằm tránh rác dữ liệu trên hệ thống quản lý dự án.

## 3. Dữ liệu đầu vào cần thu thập
| Thông tin cần có | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **File ghi âm/video hoặc Transcript thô** | Định dạng mp3, m4a, wav, mp4 từ Google Meet/Zoom/máy ghi âm hoặc file text từ công cụ họp. |
| **Từ điển thuật ngữ & Danh sách thành viên** | Tên viết tắt nội bộ, tên sản phẩm, mã dự án và danh sách họ tên + email/user ID của người tham dự. |
| **Mẫu biên bản họp chuẩn của công ty** | Cấu trúc các mục cần xuất ra (Tóm tắt điều hành, Quyết định, Rủi ro, Action Items). |
| **Hệ thống lưu trữ & Quản lý công việc đích** | Notion Database, Jira, ClickUp, Asana hoặc Google Docs + Google Sheets. |

## 4. Quy trình thực hiện từng bước
### Bước 1: Tiền xử lý âm thanh và nhận dạng giọng nói (ASR) kèm từ điển riêng
  - Tách audio (nếu đầu vào là video mp4) và chuẩn hóa chất lượng âm thanh trước khi đưa vào mô hình chuyển giọng nói thành văn bản (Whisper/Deepgram/AssemblyAI).
  - Truyền danh sách từ khóa chuyên ngành, tên riêng nhân sự vào prompt/vocabulary của ASR để giảm lỗi nghe nhầm tiếng Việt pha tiếng Anh.

### Bước 2: Phân tách người nói (Diarization) và làm sạch hội thoại
  - Ánh xạ nhãn Speaker_01, Speaker_02 sang tên thành viên thực tế dựa trên danh sách người tham dự hoặc câu chào đầu cuộc họp.
  - Loại bỏ các từ đệm dư thừa nhưng giữ nguyên mốc thời gian (timestamp) ở các đoạn tranh luận quan trọng.

### Bước 3: Trích xuất Quyết định và Action Items theo cấu trúc JSON
  - Dùng LLM phân tích transcript theo từng chủ đề, trích xuất riêng: (1) Các quyết định đã thống nhất, (2) Câu hỏi mở chưa chốt, (3) Danh sách Action Items.
  - Mỗi Action Item bắt buộc có: Mô tả việc cụ thể, Người chịu trách nhiệm chính (Owner), Deadline chuẩn hóa YYYY-MM-DD (nếu không nói rõ thì ghi 'Chưa chốt hạn') và Mức ưu tiên.

### Bước 4: Kiểm duyệt nhanh và đồng bộ lên Notion / ClickUp / Jira
  - Gửi bản nháp biên bản kèm danh sách Action Items vào kênh Slack/Telegram cho Chủ trì cuộc họp duyệt trong 1 click (hoặc chỉnh sửa nhanh).
  - Sau khi xác nhận, tự động tạo trang biên bản trên Notion/Docs và đẩy từng Action Item thành Task gắn đúng Assignee.

### Bước 5: Gửi tóm tắt cho người tham dự và nhắc việc trước hạn
  - Gửi email/tin nhắn tóm tắt biên bản kèm link trang lưu trữ cho toàn bộ thành viên cuộc họp.
  - Thiết lập nhắc nhở tự động trước hạn chót 24 giờ cho các đầu việc chưa hoàn thành.

## 5. Công thức & Quy tắc kiểm soát
- Tiêu chuẩn một Action Item hợp lệ = Động từ hành động + Kết quả đo được + 1 Owner duy nhất + Deadline cụ thể.
- Quy tắc phân biệt Thảo luận vs Quyết định: Chỉ ghi vào mục Quyết định khi có sự chốt hạ rõ ràng của người có thẩm quyền; các ý kiến đề xuất chỉ ghi ở phần Thảo luận.
- Quy tắc bảo mật file ghi âm: Xóa hoặc chuyển file ghi âm thô vào kho lưu trữ hạn chế quyền sau khi đã xuất biên bản hoàn chỉnh (nếu chứa thông tin nhạy cảm).

## 6. Lỗi thường gặp & Checklist nghiệm thu
### Lỗi thực tế cần tránh
- [!] Không cung cấp danh sách tên nhân viên và thuật ngữ chuyên ngành khiến AI phiên âm sai tên dự án và giao nhầm người.
- [!] Bơm thẳng toàn bộ câu nói bâng quơ trong cuộc họp thành Task trên Jira/ClickUp gây rác bảng công việc.
- [!] Để LLM tự suy diễn ngày hoàn thành khi trong cuộc họp chỉ nói chung chung 'tuần sau làm nhé' mà không đánh dấu là 'Cần xác nhận lại deadline'.

### Checklist đầu ra bắt buộc
- [ ] Pipeline chuyển đổi Audio/Video -> Transcript có gắn nhãn người nói và timestamp.
- [ ] Prompt trích xuất JSON gồm 3 khối: Decisions, Open Questions, Action Items.
- [ ] Tích hợp đẩy tự động sang Notion/ClickUp/Jira kèm bước duyệt nhanh (Human Approval).
- [ ] Mẫu biên bản họp chuẩn lưu trữ và tìm kiếm được theo dự án.
