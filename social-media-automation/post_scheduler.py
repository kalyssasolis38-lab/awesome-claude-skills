"""
Schedule a single post across Instagram, TikTok, and/or Facebook.

Usage:
  python post_scheduler.py \\
    --day monday \\
    --caption "Your caption here" \\
    --image /path/to/image.jpg \\
    --platforms instagram facebook tiktok
"""

import argparse
import os
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

try:
    import anthropic
    from composio import Composio, App
    from composio_claude import ComposioToolSet  # type: ignore
except ImportError:
    print("Install required packages: pip install composio composio-claude anthropic")
    sys.exit(1)


CST = ZoneInfo("America/Chicago")

# Posting schedule: day -> (hour, minute) in CST
SCHEDULE = {
    "monday": (6, 0),
    "wednesday": (12, 0),
    "friday": (18, 0),
}

CAPTION_THEMES = {
    "monday": "Pilates or Lagree fitness",
    "wednesday": "modeling or editorial",
    "friday": "lifestyle or mixed",
}

SYSTEM_PROMPT = """You are Alyssa's social media manager. Alyssa is a fitness model and creator based in El Paso, Texas.

Her brand voice: confident, disciplined, aspirational but real.
Always write captions in first person as Alyssa.
Keep captions under 150 words. Include 4-6 relevant hashtags.
End with a line that resonates with her audience."""


def get_next_scheduled_time(day: str) -> datetime:
    """Return the next occurrence of the given weekday at the scheduled CST time."""
    day_map = {
        "monday": 0, "tuesday": 1, "wednesday": 2,
        "thursday": 3, "friday": 4, "saturday": 5, "sunday": 6,
    }
    hour, minute = SCHEDULE[day]
    now = datetime.now(tz=CST)
    target_weekday = day_map[day]
    days_ahead = (target_weekday - now.weekday()) % 7
    if days_ahead == 0 and now.hour >= hour:
        days_ahead = 7  # already past today's slot, use next week
    target = now + timedelta(days=days_ahead)
    scheduled = target.replace(hour=hour, minute=minute, second=0, microsecond=0)
    return scheduled.astimezone(timezone.utc)


def generate_caption(day: str, context: str) -> str:
    """Use Claude to generate a brand-consistent caption for the given day."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ANTHROPIC_API_KEY not set — skipping AI caption generation.")
        return context

    client = anthropic.Anthropic(api_key=api_key)
    theme = CAPTION_THEMES.get(day, "lifestyle")
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=300,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": (
                    f"Write a {theme} caption for my {day.title()} post.\n"
                    f"Context: {context}\n"
                    "Write it in first person as Alyssa."
                ),
            }
        ],
    )
    return message.content[0].text.strip()


def schedule_facebook_post(
    composio: Composio,
    caption: str,
    scheduled_utc: datetime,
    image_url: str | None,
) -> None:
    entity = composio.get_entity(id="alyssa")
    connection = entity.get_connection(app=App.FACEBOOK)
    toolset = ComposioToolSet(entity_id="alyssa")

    # Get page ID
    pages_result = toolset.execute_action(
        action="FACEBOOK_LIST_MANAGED_PAGES",
        params={},
        entity_id="alyssa",
    )
    pages = pages_result.get("data", {}).get("data", [])
    if not pages:
        print("Facebook: No managed pages found. Make sure a Facebook Page is connected.")
        return

    page_id = pages[0]["id"]
    unix_ts = int(scheduled_utc.timestamp())

    toolset.execute_action(
        action="FACEBOOK_CREATE_POST",
        params={
            "page_id": page_id,
            "message": caption,
            "published": False,
            "scheduled_publish_time": unix_ts,
            **({"link": image_url} if image_url else {}),
        },
        entity_id="alyssa",
    )
    print(f"Facebook: Scheduled for {scheduled_utc.strftime('%Y-%m-%d %H:%M UTC')}")


def schedule_instagram_post(
    composio: Composio,
    caption: str,
    scheduled_utc: datetime,
    image_url: str | None,
) -> None:
    if not image_url:
        print("Instagram: Skipped — image URL required for Instagram posts.")
        return

    toolset = ComposioToolSet(entity_id="alyssa")
    unix_ts = int(scheduled_utc.timestamp())

    toolset.execute_action(
        action="INSTAGRAM_CREATE_PHOTO_POST",
        params={
            "image_url": image_url,
            "caption": caption,
            "scheduled_publish_time": unix_ts,
        },
        entity_id="alyssa",
    )
    print(f"Instagram: Scheduled for {scheduled_utc.strftime('%Y-%m-%d %H:%M UTC')}")


def schedule_tiktok_post(
    composio: Composio,
    caption: str,
    scheduled_utc: datetime,
    video_url: str | None,
) -> None:
    if not video_url:
        print("TikTok: Skipped — video URL required for TikTok posts.")
        return

    toolset = ComposioToolSet(entity_id="alyssa")
    unix_ts = int(scheduled_utc.timestamp())

    try:
        toolset.execute_action(
            action="TIKTOK_CREATE_VIDEO",
            params={
                "video_url": video_url,
                "caption": caption,
                "scheduled_time": unix_ts,
            },
            entity_id="alyssa",
        )
        print(f"TikTok: Scheduled for {scheduled_utc.strftime('%Y-%m-%d %H:%M UTC')}")
    except Exception as e:
        print(f"TikTok: Could not schedule automatically ({e}).")
        print("  TikTok has limited API scheduling — post manually at the scheduled time.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Schedule a social media post for Alyssa")
    parser.add_argument("--day", required=True, choices=["monday", "wednesday", "friday"])
    parser.add_argument("--caption", help="Caption text (or context for AI generation)")
    parser.add_argument("--generate", action="store_true", help="Use Claude to generate caption")
    parser.add_argument("--image", help="Path or URL to image file")
    parser.add_argument("--video", help="Path or URL to video file")
    parser.add_argument(
        "--platforms",
        nargs="+",
        choices=["instagram", "facebook", "tiktok"],
        default=["instagram", "facebook", "tiktok"],
    )
    args = parser.parse_args()

    api_key = os.environ.get("COMPOSIO_API_KEY")
    if not api_key:
        print("Error: COMPOSIO_API_KEY not set. Get yours at https://platform.composio.dev")
        sys.exit(1)

    composio = Composio(api_key=api_key)
    scheduled_utc = get_next_scheduled_time(args.day)

    caption = args.caption or ""
    if args.generate and caption:
        print("Generating caption with Claude...")
        caption = generate_caption(args.day, caption)
        print(f"\nGenerated caption:\n{caption}\n")
    elif not caption:
        print("Error: provide --caption text or use --generate with context")
        sys.exit(1)

    print(f"\nScheduling {args.day.title()} post for {scheduled_utc.strftime('%A %Y-%m-%d %H:%M UTC')}")
    print(f"Platforms: {', '.join(args.platforms)}\n")

    if "facebook" in args.platforms:
        schedule_facebook_post(composio, caption, scheduled_utc, args.image)

    if "instagram" in args.platforms:
        schedule_instagram_post(composio, caption, scheduled_utc, args.image)

    if "tiktok" in args.platforms:
        schedule_tiktok_post(composio, caption, scheduled_utc, args.video)

    print("\nDone.")


if __name__ == "__main__":
    main()
