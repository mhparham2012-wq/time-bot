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
    (0, 0), (1, 1), (2, 2), (3, 3), (4, 4), (5, 5),
    (6, 6), (7, 7), (8, 8), (9, 9), (10, 10), (11, 11),
    (12, 12), (13, 13), (14, 14), (15, 15), (16, 16), (17, 17),
    (18, 18), (19, 19), (20, 20), (21, 21), (22, 22), (23, 23),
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

        if current in TARGET_TIMES and current not in sent_today:
            await send_message(client)
            sent_today.add(current)

        await asyncio.sleep(30)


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
