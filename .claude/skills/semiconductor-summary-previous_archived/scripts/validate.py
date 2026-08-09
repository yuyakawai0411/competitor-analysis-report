"""
出力サマリーファイルの品質チェックスクリプト。
SKILL.md の Step 6 から呼び出されることを想定しているが、単独でも実行可能。

Usage:
    python .claude/skills/semiconductor-summary/scripts/validate.py <summary_file_path>
"""

import sys
import re

REQUIRED_FIELDS = ["製品名", "スペック概要", "対象マーケット", "競合との差分", "情報源URL", "取得日"]
URL_PATTERN = re.compile(r"https?://\S+")
DATE_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}")
NO_PRODUCT_MARKER = "新製品情報は見つかりませんでした"


def parse_entries(content: str) -> list[str]:
    """'==============================' 区切りでエントリを分割する。"""
    blocks = content.split("=" * 30)
    return [b.strip() for b in blocks if b.strip() and "製品名:" in b]


def check_required_fields(entry: str) -> list[str]:
    missing = []
    for field in REQUIRED_FIELDS:
        if not re.search(re.escape(field) + r"\s*:", entry):
            missing.append(field)
    return missing


def check_url(entry: str) -> bool:
    return bool(URL_PATTERN.search(entry))


def check_date(entry: str) -> bool:
    return bool(DATE_PATTERN.search(entry))


def validate(file_path: str) -> bool:
    try:
        with open(file_path, encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        print(f"[ERROR] ファイルが見つかりません: {file_path}")
        return False

    if NO_PRODUCT_MARKER in content:
        print("[警告] 取得件数が0件です。情報源への接続を確認してください")
        return True

    entries = parse_entries(content)
    total_checks = 4
    passed = 0
    all_passed = True

    if len(entries) == 0:
        print("[警告] 取得件数が0件です。情報源への接続を確認してください")
        all_passed = False
    else:
        passed += 1

    field_ok = True
    for entry in entries:
        missing = check_required_fields(entry)
        if missing:
            print(f"[警告] 必須フィールドが不足しているエントリがあります: {', '.join(missing)}")
            field_ok = False
            all_passed = False
            break
    if field_ok:
        passed += 1

    url_ok = all(check_url(e) for e in entries)
    if not url_ok:
        print("[警告] 情報源URLが記載されていないエントリがあります")
        all_passed = False
    else:
        passed += 1

    date_ok = all(check_date(e) for e in entries)
    if not date_ok:
        print("[警告] 取得日が記載されていないエントリがあります")
        all_passed = False
    else:
        passed += 1

    print(f"品質チェック: {passed}/{total_checks} 項目クリア")
    return all_passed


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: python {sys.argv[0]} <summary_file_path>")
        sys.exit(1)

    success = validate(sys.argv[1])
    sys.exit(0 if success else 1)
