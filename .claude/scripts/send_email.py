import json
import os
import smtplib
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.parent


def load_config():
    config_path = BASE_DIR / ".claude/skills/semiconductor-summary/config/email_config.json"
    with open(config_path, encoding="utf-8") as f:
        return json.load(f)


def load_report(year: int, month: int, company: str) -> str:
    report_path = BASE_DIR / f"output/summaries/{year}-{month:02d}_{company}.txt"
    if not report_path.exists():
        raise FileNotFoundError(f"レポートが見つかりません: {report_path}")
    return report_path.read_text(encoding="utf-8")


def send_email(year: int, month: int, company: str):
    gmail_address = os.environ.get("GMAIL_ADDRESS")
    gmail_app_password = os.environ.get("GMAIL_APP_PASSWORD")

    if not gmail_address:
        raise EnvironmentError("環境変数 GMAIL_ADDRESS が設定されていません。")
    if not gmail_app_password:
        raise EnvironmentError("環境変数 GMAIL_APP_PASSWORD が設定されていません。")

    config = load_config()
    report_body = load_report(year, month, company)

    subject = config["subject_template"].format(
        company=company, year=year, month=month
    )

    msg = MIMEMultipart()
    msg["From"] = gmail_address
    msg["To"] = ", ".join(config["to_addresses"])
    msg["Subject"] = subject
    msg.attach(MIMEText(report_body, "plain", "utf-8"))

    with smtplib.SMTP(config["smtp_host"], config["smtp_port"]) as server:
        server.ehlo()
        server.starttls()
        server.login(gmail_address, gmail_app_password)
        server.sendmail(gmail_address, config["to_addresses"], msg.as_string())

    print(f"送信完了: {subject}")
    print(f"送信先: {', '.join(config['to_addresses'])}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("使い方: python .claude/scripts/send_email.py <company> <year> <month>")
        print("例:     python .claude/scripts/send_email.py Infineon 2026 5")
        sys.exit(1)

    company = sys.argv[1]
    year = int(sys.argv[2])
    month = int(sys.argv[3])

    try:
        send_email(year, month, company)
    except FileNotFoundError as e:
        print(f"エラー: {e}")
        sys.exit(1)
    except EnvironmentError as e:
        print(f"エラー: {e}")
        sys.exit(1)
    except smtplib.SMTPException as e:
        print(f"メール送信エラー: {e}")
        sys.exit(1)
