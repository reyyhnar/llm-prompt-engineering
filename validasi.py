import json
from pathlib import Path
from datetime import datetime

folder = Path(__file__).parent / "outputs"

expected = [
    {"timestamp": "2026-12-27T08:00:00Z", "level": "ERROR",
     "service": "auth", "error_code": "AUTH_401", "retryable": False},

    {"timestamp": "2026-12-27T08:01:00Z", "level": "ERROR",
     "service": "payment", "error_code": "PAY_503", "retryable": True},

    {"timestamp": "2026-12-27T08:02:00Z", "level": "WARN",
     "service": "database", "error_code": "DB_408", "retryable": True},

    {"timestamp": "2026-12-27T08:03:00Z", "level": "ERROR",
     "service": "storage", "error_code": None, "retryable": False},

    {"timestamp": "2026-12-27T08:04:00Z", "level": "ERROR",
     "service": "notification", "error_code": None, "retryable": True}
]

def valid_schema(data):
    fields = {"timestamp", "level", "service",
              "error_code", "retryable"}

    if not isinstance(data, dict) or set(data) != fields:
        return False

    if not isinstance(data["timestamp"], str):
        return False

    try:
        datetime.strptime(data["timestamp"], "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False

    return (
        data["level"] in ["INFO", "WARN", "ERROR", "DEBUG"]
        and isinstance(data["service"], str)
        and (data["error_code"] is None
             or isinstance(data["error_code"], str))
        and (data["retryable"] is None
             or isinstance(data["retryable"], bool))
    )

for version in range(1, 5):
    parsed = 0
    valid = 0
    correct = 0
    tested = 0

    print(f"\n========== V{version} ==========")

    for i in range(1, 6):
        path = folder / f"V{version}-{i}.txt"

        if not path.exists():
            print(f"Data {i}: File belum tersedia")
            continue

        tested += 1

        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
            parsed += 1

            if valid_schema(data):
                valid += 1

                if data == expected[i - 1]:
                    correct += 1
                    print(f"Data {i}: Valid dan akurat")
                else:
                    print(f"Data {i}: Valid tetapi tidak akurat")
            else:
                print(f"Data {i}: Skema tidak sesuai")

        except json.JSONDecodeError:
            print(f"Data {i}: JSON tidak valid")

    print("------------------------")
    print(f"File diuji: {tested}/5")
    print(f"Parsing berhasil: {parsed}/5")
    print(f"Skema valid: {valid}/5")
    print(f"Output akurat: {correct}/5")

    if tested == 5:
        print(f"Akurasi: {correct / 5 * 100:.0f}%")
    else:
        print("Akurasi belum dihitung: pengujian belum lengkap")
