<#
.SYNOPSIS
PowerShell runner for standalone skill repository aia-meeting-transcript-action-tracker.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/aia-meeting-transcript-action-tracker'
)

$ErrorActionPreference = 'Stop'
$SkillId = '456'
$SkillSlug = 'aia-meeting-transcript-action-tracker'
$RepoUrl = 'https://github.com/vbc-official/aia-meeting-transcript-action-tracker.git'

$RequiredInputs = @(
    @{ Field = 'File ghi âm/video hoặc Transcript thô'; Detail = 'Định dạng mp3, m4a, wav, mp4 từ Google Meet/Zoom/máy ghi âm hoặc file text từ công cụ họp.' },
    @{ Field = 'Từ điển thuật ngữ & Danh sách thành viên'; Detail = 'Tên viết tắt nội bộ, tên sản phẩm, mã dự án và danh sách họ tên + email/user ID của người tham dự.' },
    @{ Field = 'Mẫu biên bản họp chuẩn của công ty'; Detail = 'Cấu trúc các mục cần xuất ra (Tóm tắt điều hành, Quyết định, Rủi ro, Action Items).' },
    @{ Field = 'Hệ thống lưu trữ & Quản lý công việc đích'; Detail = 'Notion Database, Jira, ClickUp, Asana hoặc Google Docs + Google Sheets.' }
)
$Checklist = @(
    'Pipeline chuyển đổi Audio/Video -> Transcript có gắn nhãn người nói và timestamp.',
    'Prompt trích xuất JSON gồm 3 khối: Decisions, Open Questions, Action Items.',
    'Tích hợp đẩy tự động sang Notion/ClickUp/Jira kèm bước duyệt nhanh (Human Approval).',
    'Mẫu biên bản họp chuẩn lưu trữ và tìm kiếm được theo dự án.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Chuyển bản ghi âm cuộc họp thành biên bản và danh sách việc cần làm'
            Category = 'AI Agent, Tự động hóa & BI Dữ liệu'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
