import asyncio
import datetime
import os
from spluslib import SplusClient
from spluslib._base.sessions import StringSession

# ====================== تنظیمات ======================
SPLUS_SESSION = os.environ.get("SPLUS_SESSION", "").strip()
GROUP_ID = -1000026110166
MESSAGE = "تایم"

TARGET_TIMES = [
    # ساعت‌های اصلی XX:XX
    (0, 0), (1, 1), (2, 2), (3, 3), (4, 4), (5, 5),
    (6, 6), (7, 7), (8, 8), (9, 9), (10, 10), (11, 11),
    (12, 12), (13, 13), (14, 14), (15, 15), (16, 16), (17, 17),
    (18, 18), (19, 19), (20, 20), (21, 21), (22, 22), (23, 23),

    # ساعت‌های اضافه
    (0, 7),
    (0, 56),
    (1, 10),
    (1, 34),
    (2, 22),
    (2, 47),
    (3, 9),
    (3, 33),
    (4, 56),
    (5, 17),
    (12, 34),
]

def get_tehran_now():
    return datetime.datetime.utcnow() + datetime.timedelta(hours=3, minutes=30)


def extract_id(value):
    if value is None:
        return None
    if isinstance(value, dict):
        return value.get("id")
    return getattr(value, "id", None)


def extract_username(value):
    if value is None:
        return None
    if isinstance(value, dict):
        return value.get("username")
    return getattr(value, "username", None)


def seconds_until_next_target(now):
    """چند ثانیه تا نزدیک‌ترین زمان هدف مونده"""
    current_seconds = now.hour * 3600 + now.minute * 60 + now.second

    candidates = []
    for h, m in TARGET_TIMES:
        target_seconds = h * 3600 + m * 60
        diff = target_seconds - current_seconds
        if diff <= 0:
            diff += 24 * 3600  # برای روز بعد
        candidates.append(diff)

    return min(candidates)


async def send_message(client):
    try:
        await client.send_message(GROUP_ID, MESSAGE)
        now = get_tehran_now()
        print(f"[{now.strftime('%Y-%m-%d %H:%M:%S')}] پیام ارسال شد: {MESSAGE}")
    except Exception as e:
        print(f"خطا در ارسال پیام: {e}")


async def scheduler(client):
    sent_today = set()
    last_day = None

    while True:
        now = get_tehran_now()
        current = (now.hour, now.minute)
        day_key = now.strftime("%Y-%m-%d")

        if last_day != day_key:
            sent_today.clear()
            last_day = day_key

        # اگر دقیقاً روی ساعت هدف هستیم و هنوز نفرستادیم
        if current in TARGET_TIMES and current not in sent_today and now.second < 20:
            await send_message(client)
            sent_today.add(current)

        # محاسبه فاصله تا هدف بعدی
        wait = seconds_until_next_target(now)

        if wait > 60:
            # هنوز خیلی مونده → هر ۳۰ ثانیه چک کن
            sleep_time = 30
        elif wait > 10:
            # نزدیک شدیم → هر ۵ ثانیه
            sleep_time = 5
        else:
            # خیلی نزدیکیم → هر ۱ ثانیه
            sleep_time = 1

        await asyncio.sleep(sleep_time)


def parse_session(value):
    value = value.removeprefix("SPLUS_SESSION=")
    candidate = ""
    for part in value.replace('"', " ").replace("'", " ").split():
        candidate += part
        try:
            session = StringSession(candidate)
        except Exception:
            continue
        if session.auth_key:
            return session
    raise SystemExit("SPLUS_SESSION نامعتبر است.")


async def main():
    if not SPLUS_SESSION:
        raise SystemExit("SPLUS_SESSION تنظیم نشده.")

    client = SplusClient(parse_session(SPLUS_SESSION), device_model="Time Bot")
    await client.connect()

    if not await client.is_user_authorized():
        raise SystemExit("سشن نامعتبره. دوباره لاگین کن.")

    me = await client.get_me()
    username = extract_username(me)
    user_id = extract_id(me)
    print(f"لاگین شد: {username or user_id}")
    print("ربات زمان‌بندی در حال اجراست...")
    print("ساعت‌های هدف:", TARGET_TIMES)

    await scheduler(client)


if __name__ == "__main__":
    asyncio.run(main())
