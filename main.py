import re
import csv
import random
import string
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple


# =======================================
# 1. 유틸 함수들
# =======================================

def random_date(start_year: int = 1950, end_year: int = 2020) -> datetime:
    """start_year ~ end_year 사이의 랜덤 날짜 생성"""
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    delta_days = (end - start).days
    random_days = random.randint(0, delta_days)
    return start + timedelta(days=random_days)


def luhn_check(number: str) -> bool:
    """신용카드 번호 Luhn 체크"""
    # 숫자만 남기기
    digits = [int(d) for d in re.sub(r"\D", "", number)]
    if len(digits) < 13:
        return False

    checksum = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0


def luhn_generate(prefix: str = "", length: int = 16) -> str:
    """주어진 prefix로 Luhn 유효한 번호 생성 (신용카드 모사용)"""
    # prefix를 숫자로 정리
    digits = [int(d) for d in re.sub(r"\D", "", prefix)]
    # 길이-1 까지 랜덤 채우기 (마지막은 체크디지트)
    while len(digits) < length - 1:
        digits.append(random.randint(0, 9))

    # 체크디지트 계산
    checksum = 0
    parity = (length - 1) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d2 = d * 2
            if d2 > 9:
                d2 -= 9
        else:
            d2 = d
        checksum += d2

    check_digit = (10 - (checksum % 10)) % 10
    digits.append(check_digit)

    # 예: "4440 1234 5678 1234" 형태로 반환 (옵션)
    s = "".join(str(d) for d in digits)
    # 그룹 나누기 (4-4-4-4)
    grouped = " ".join(s[i:i+4] for i in range(0, len(s), 4))
    return grouped


# =======================================
# 2. 주민등록번호 생성 + 검증
# =======================================

def generate_korean_rrn() -> str:
    """
    한국 주민등록번호 형식의 synthetic 데이터 생성.
    - YYMMDD-GXXXXXX
    - 성별/세기 코드: (단순화) 1900~1999(1,2), 2000~2099(3,4)
    - 실제 유효 체크섬까지 맞게 생성
    """
    # 1) 랜덤 생년월일
    birth = random_date(1950, 2020)
    yy = birth.year % 100
    mm = birth.month
    dd = birth.day

    # 2) 성별/세기 코드
    if birth.year < 2000:
        gender_code = random.choice([1, 2])  # 1: 남(1900~1999), 2: 여
    else:
        gender_code = random.choice([3, 4])  # 3: 남(2000~2099), 4: 여

    # 3) 뒤 6자리 중 앞 5자리 랜덤
    middle_to_last_5 = [random.randint(0, 9) for _ in range(5)]

    # 4) 이제 체크디지트 계산을 위해 12자리 구성
    #   a1 a2 a3 a4 a5 a6 - a7  a8 a9 a10 a11 a12 a13
    #   YY  MM  DD           gender + 5자리 + check digit
    nums = [
        yy // 10, yy % 10,
        mm // 10, mm % 10,
        dd // 10, dd % 10,
        gender_code
    ] + middle_to_last_5

    # 5) 체크섬 계산 (마지막 a13 제외한 12자리)
    #   sum(a1*2 + a2*3 + ... + a12*5)
    weights = [2, 3, 4, 5, 6, 7, 8, 9, 2, 3, 4, 5]
    s = sum(n * w for n, w in zip(nums, weights))
    check = (11 - (s % 11)) % 10  # 마지막 자리

    nums.append(check)

    # 문자열로 변환
    first = f"{yy:02d}{mm:02d}{dd:02d}"
    last = "".join(str(d) for d in nums[6:])
    return f"{first}-{last}"


def is_valid_korean_rrn(rrn: str) -> bool:
    """주민번호 형식 + 체크섬으로 검증"""
    m = re.match(r"^(\d{6})-(\d{7})$", rrn)
    if not m:
        return False

    digits = [int(d) for d in (m.group(1) + m.group(2))]
    if len(digits) != 13:
        return False

    weights = [2, 3, 4, 5, 6, 7, 8, 9, 2, 3, 4, 5]
    s = sum(d * w for d, w in zip(digits[:12], weights))
    check = (11 - (s % 11)) % 10
    return check == digits[12]


# =======================================
# 3. 기타 민감정보 생성기
# =======================================

def generate_korean_phone() -> str:
    """한국 휴대폰 번호 010-XXXX-XXXX 형태"""
    mid = random.randint(1000, 9999)
    last = random.randint(1000, 9999)
    return f"010-{mid:04d}-{last:04d}"


def generate_email() -> str:
    """랜덤 이메일 주소"""
    username_len = random.randint(5, 10)
    domain_len = random.randint(3, 7)
    username = "".join(random.choices(string.ascii_lowercase + string.digits, k=username_len))
    domain = "".join(random.choices(string.ascii_lowercase, k=domain_len))
    tld = random.choice(["com", "net", "org", "co.kr"])
    return f"{username}@{domain}.{tld}"


def generate_credit_card() -> str:
    """Luhn 유효한 synthetic 신용카드 번호 생성"""
    # 예: Visa(4로 시작), MasterCard(5로 시작) 등 간단히 흉내
    prefix = random.choice(["4", "5"])
    return luhn_generate(prefix=prefix, length=16)


def generate_aws_access_key() -> str:
    """AKIA + 16자리 대문자/숫자"""
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=16))
    return f"AKIA{suffix}"


# =======================================
# 4. 룰베이스 (Regex + 구조검증) 탐지기
# =======================================

# 4-1. Regex 패턴 정의
SENSITIVE_PATTERNS = {
    "korean_rrn": re.compile(r"\b\d{6}-\d{7}\b"),
    "korean_phone": re.compile(r"\b01[016789]-\d{3,4}-\d{4}\b"),
    "email": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    "credit_card": re.compile(r"\b(?:\d[ -]*?){13,16}\b"),
    "aws_access_key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "ipv4": re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
}

# 4-2. 추가 구조 검증이 필요한 타입 (주민번호, 신용카드 등)


def post_process_validation(type_name: str, value: str) -> bool:
    """
    Regex로 걸린 값에 대해 추가 구조 검증.
    True면 정말 민감정보로 확정, False면 오탐으로 무시.
    """
    if type_name == "korean_rrn":
        return is_valid_korean_rrn(value)
    elif type_name == "credit_card":
        return luhn_check(value)
    else:
        # 나머지는 Regex만으로 충분하다고 가정
        return True


def detect_sensitive_in_text(text: str) -> List[Dict[str, Any]]:
    """
    하나의 문자열(text)에 대해
    - 모든 패턴을 돌면서
    - 매칭되는 민감정보 리스트 반환
    """
    results = []
    for tname, pattern in SENSITIVE_PATTERNS.items():
        for m in pattern.finditer(text):
            candidate = m.group(0)
            if post_process_validation(tname, candidate):
                results.append(
                    {
                        "type": tname,
                        "value": candidate,
                        "start": m.start(),
                        "end": m.end(),
                    }
                )
    return results


# =======================================
# 5. Synthetic 데이터 생성 + CSV 저장
# =======================================

SENSITIVE_TYPES = [
    "korean_rrn",
    "korean_phone",
    "email",
    "credit_card",
    "aws_access_key",
]


def generate_sensitive_value(type_name: str) -> str:
    """타입별 synthetic 민감정보 하나 생성"""
    if type_name == "korean_rrn":
        return generate_korean_rrn()
    elif type_name == "korean_phone":
        return generate_korean_phone()
    elif type_name == "email":
        return generate_email()
    elif type_name == "credit_card":
        return generate_credit_card()
    elif type_name == "aws_access_key":
        return generate_aws_access_key()
    else:
        raise ValueError(f"Unknown type: {type_name}")


def generate_synthetic_dataset_csv(
    num_rows: int = 200,
    output_path: str = "synthetic_sensitive_data.csv",
    include_non_sensitive: bool = True,
):
    """
    다양한 타입의 synthetic 민감정보를 생성해서 CSV로 저장.
    컬럼 예시:
    - id: 행 번호
    - type: 데이터 타입 (korean_rrn, email, ...)
    - value: 실제 값
    - text_context: (옵션) 문장 속에 섞인 형태
    """
    fieldnames = ["id", "type", "value", "text_context"]

    with open(output_path, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for i in range(1, num_rows + 1):
            tname = random.choice(SENSITIVE_TYPES)
            value = generate_sensitive_value(tname)

            # 간단한 free-text 문맥 예시
            templates = [
                f"안녕하세요, 제 {tname} 는 {value} 입니다.",
                f"테스트 데이터: {value}",
                f"로그에 이런 값이 찍혔습니다 -> {value}",
                f"{tname} 값: {value}",
            ]

            text_context = random.choice(templates)

            writer.writerow(
                {
                    "id": i,
                    "type": tname,
                    "value": value,
                    "text_context": text_context,
                }
            )

        # 원하면 민감정보 없는 행도 추가 (오탐 테스트용)
        if include_non_sensitive:
            for j in range(num_rows + 1, num_rows + 21):
                text = "이 문장에는 민감한 정보가 포함되어 있지 않습니다."
                writer.writerow(
                    {
                        "id": j,
                        "type": "non_sensitive",
                        "value": "",
                        "text_context": text,
                    }
                )

    print(f"[+] CSV 생성 완료: {output_path}")


# =======================================
# 6. CSV 기반 룰베이스 탐지
# =======================================

def scan_csv_with_rule_based_detector(
    input_path: str = "synthetic_sensitive_data.csv",
    output_path: str = "detection_results.csv",
) -> None:
    """
    CSV의 text_context / value를 돌면서 rule-based로 탐지하고
    탐지 결과를 별도 CSV 파일로 저장.
    """
    results: List[Dict[str, Any]] = []

    with open(input_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row_id = row["id"]
            text_context = row.get("text_context", "") or ""
            value = row.get("value", "") or ""

            # 1) text_context 전체 스캔
            detections = detect_sensitive_in_text(text_context)

            # 2) value 필드도 별도 스캔 (혹시 context와 별도로 저장된 경우)
            if value:
                detections += detect_sensitive_in_text(value)

            for d in detections:
                results.append(
                    {
                        "row_id": row_id,
                        "detected_type": d["type"],
                        "detected_value": d["value"],
                        "span": f"{d['start']}~{d['end']}",
                        "source_field": "text_context" if d["value"] in text_context else "value",
                    }
                )

    # 결과 CSV로 저장
    fieldnames = ["row_id", "detected_type", "detected_value", "span", "source_field"]
    with open(output_path, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            writer.writerow(r)

    print(f"[+] 탐지 결과 CSV 생성 완료: {output_path}")
    print(f"[+] 총 탐지 건수: {len(results)}")


# =======================================
# 7. 직접 실행 예시
# =======================================

if __name__ == "__main__":
    # 1) synthetic 민감정보 데이터 생성 & CSV 저장
    generate_synthetic_dataset_csv(
        num_rows=200,
        output_path="synthetic_sensitive_data.csv",
        include_non_sensitive=True,
    )

    # 2) 룰베이스 탐지기로 CSV 스캔
    scan_csv_with_rule_based_detector(
        input_path="synthetic_sensitive_data.csv",
        output_path="detection_results.csv",
    )
