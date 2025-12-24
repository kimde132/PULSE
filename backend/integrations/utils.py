import re
from datetime import datetime, timedelta

def parse_relative_time(time_str):
    """
    토스 댓글 시간 문자열 파싱
    예: '방금 전', '10분 전', '2시간 전', '1일 전', '2023.05.05'
    """
    now = datetime.now()
    if not time_str:
        return now

    time_str = time_str.strip()

    # 1. "방금 전"
    if "방금" in time_str:
        return now

    # 2. "분 전" (예: 5분 전)
    minutes_match = re.search(r'(\d+)분 전', time_str)
    if minutes_match:
        minutes = int(minutes_match.group(1))
        return now - timedelta(minutes=minutes)

    # 3. "시간 전" (예: 2시간 전)
    hours_match = re.search(r'(\d+)시간 전', time_str)
    if hours_match:
        hours = int(hours_match.group(1))
        return now - timedelta(hours=hours)

    # 4. "일 전" (예: 2일 전)
    days_match = re.search(r'(\d+)일 전', time_str)
    if days_match:
        days = int(days_match.group(1))
        return now - timedelta(days=days)
    
    # 5. "년.월.일" (예: 2023.12.25) - 오래된 댓글
    try:
        if '.' in time_str:
            return datetime.strptime(time_str, "%Y.%m.%d")
    except:
        pass

    # 파싱 실패 시 현재 시간 반환
    return now