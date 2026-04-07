"""
Weekly scheduler — queues all three posts (Mon/Wed/Fri) for the upcoming week.
Run this once at the start of each week.

Usage: python weekly_scheduler.py
"""

import os
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

try:
    import anthropic
    from composio import Composio
    from composio_claude import ComposioToolSet  # type: ignore
except ImportError:
    print("Install required packages: pip install composio composio-claude anthropic")
    sys.exit(1)

from post_scheduler import (
    generate_caption,
    get_next_scheduled_time,
    schedule_facebook_post,
    schedule_instagram_post,
    schedule_tiktok_post,
)

CST = ZoneInfo("America/Chicago")

WEEKLY_PLAN = [
    {
        "day": "monday",
        "theme": "Pilates or Lagree fitness session",
        "hashtags": "#Pilates #Lagree #ElPasoFitness #MorningWorkout #FitnessMotivation",
    },
    {
        "day": "wednesday",
        "theme": "Modeling or editorial shoot",
        "hashtags": "#EditorialFashion #ElPaso #ModelLife #Confidence #FashionPhotography",
    },
    {
        "day": "friday",
        "theme": "Lifestyle or mixed content",
        "hashtags": "#ElPasoLife #FridayVibes #FitnessAndFashion #WeekendReady #ContentCreator",
    },
]


def prompt_for_content(day_plan: dict) -> dict:
    """Interactively collect content details for a post."""
    day = day_plan["day"]
    theme = day_plan["theme"]

    print(f"\n{'='*50}")
    print(f"  {day.title()} — {theme}")
    print(f"{'='*50}")

    context = input(f"Describe today's {theme} content (2-3 sentences): ").strip()
    image_url = input("Image URL (leave blank to skip): ").strip() or None
    video_url = input("Video URL for TikTok (leave blank to skip): ").strip() or None

    return {
        "day": day,
        "context": context,
        "image_url": image_url,
        "video_url": video_url,
    }


def main() -> None:
    api_key = os.environ.get("COMPOSIO_API_KEY")
    if not api_key:
        print("Error: COMPOSIO_API_KEY not set. Get yours at https://platform.composio.dev")
        sys.exit(1)

    composio = Composio(api_key=api_key)

    print("\nAlyssa's Weekly Social Media Scheduler")
    print("Platforms: Instagram, TikTok, Facebook")
    print("Schedule: Mon 6am / Wed 12pm / Fri 6pm (CST)\n")
    print("This will queue all 3 posts for the upcoming week.")
    print("Have your image/video URLs ready.\n")

    posts = []
    for plan in WEEKLY_PLAN:
        content = prompt_for_content(plan)
        posts.append({**plan, **content})

    print("\n\nGenerating captions with Claude and scheduling posts...\n")

    for post in posts:
        day = post["day"]
        context = f"{post['context']} {post['hashtags']}"

        print(f"Generating {day.title()} caption...")
        caption = generate_caption(day, context)
        print(f"Caption: {caption[:80]}...\n")

        scheduled_utc = get_next_scheduled_time(day)

        schedule_facebook_post(composio, caption, scheduled_utc, post["image_url"])
        schedule_instagram_post(composio, caption, scheduled_utc, post["image_url"])
        schedule_tiktok_post(composio, caption, scheduled_utc, post["video_url"])

    print("\n\nAll posts scheduled for the week.")
    print("Monday   6:00 AM CST — Fitness")
    print("Wednesday 12:00 PM CST — Modeling/Editorial")
    print("Friday   6:00 PM CST — Lifestyle")


if __name__ == "__main__":
    main()
