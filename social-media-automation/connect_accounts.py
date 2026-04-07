"""
Connect Alyssa's social media accounts via Composio OAuth.
Usage: python connect_accounts.py --platform instagram|facebook|tiktok
"""

import argparse
import os
import sys

try:
    from composio import Composio, App
except ImportError:
    print("Install required packages: pip install composio anthropic")
    sys.exit(1)


PLATFORM_MAP = {
    "instagram": App.INSTAGRAM,
    "facebook": App.FACEBOOK,
    "tiktok": App.TIKTOK,
}

PLATFORM_NOTES = {
    "instagram": (
        "Make sure your Instagram account is set to Creator or Business. "
        "Personal accounts cannot schedule posts via the API."
    ),
    "facebook": (
        "Connect your Facebook PAGE, not your personal profile. "
        "Only Pages support scheduled publishing."
    ),
    "tiktok": (
        "TikTok's API has limited scheduling. "
        "Posts will be queued and may require a final manual publish step."
    ),
}


def connect_platform(platform: str) -> None:
    api_key = os.environ.get("COMPOSIO_API_KEY")
    if not api_key:
        print("Error: COMPOSIO_API_KEY environment variable is not set.")
        print("Get your free key at https://platform.composio.dev")
        sys.exit(1)

    if platform not in PLATFORM_MAP:
        print(f"Unknown platform '{platform}'. Choose: instagram, facebook, tiktok")
        sys.exit(1)

    print(f"\nConnecting {platform.title()}...")
    if platform in PLATFORM_NOTES:
        print(f"Note: {PLATFORM_NOTES[platform]}\n")

    client = Composio(api_key=api_key)

    # Initiate OAuth connection
    connection_request = client.connected_accounts.initiate(
        app_name=PLATFORM_MAP[platform],
        entity_id="alyssa",  # persistent user ID
    )

    print(f"Open this URL in your browser to authorize {platform.title()}:")
    print(f"\n  {connection_request.redirect_url}\n")
    input("After authorizing, press Enter to verify the connection...")

    # Verify the connection completed
    try:
        entity = client.get_entity(id="alyssa")
        connected = entity.get_connection(app=PLATFORM_MAP[platform])
        print(f"\n{platform.title()} connected successfully!")
        print(f"Connection ID: {connected.id}")
    except Exception as e:
        print(f"\nCould not verify connection: {e}")
        print("If you completed the OAuth flow, the connection should still work.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Connect Alyssa's social media accounts via Composio"
    )
    parser.add_argument(
        "--platform",
        required=True,
        choices=["instagram", "facebook", "tiktok"],
        help="Platform to connect",
    )
    args = parser.parse_args()
    connect_platform(args.platform)


if __name__ == "__main__":
    main()
