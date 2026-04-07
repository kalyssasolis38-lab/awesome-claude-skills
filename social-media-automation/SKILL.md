---
name: social-media-automation
description: Automate Instagram, TikTok, and Facebook posting with scheduled content, brand-consistent captions, and multi-platform publishing via Composio. Tailored for fitness and lifestyle creators.
requires:
  mcp:
    - rube
---

# Social Media Automation — Alyssa's Content Schedule

Automate posting to Instagram, TikTok, and Facebook on a fixed Mon/Wed/Fri schedule with brand-consistent captions written in first person.

**Toolkit docs:** [composio.dev/toolkits](https://composio.dev/toolkits)

---

## Creator Profile

| Field | Value |
|-------|-------|
| **Creator** | Alyssa |
| **Location** | El Paso, Texas |
| **Niche** | Fitness (Pilates/Lagree) + Modeling/Editorial + Lifestyle |
| **Brand Voice** | Confident, disciplined, aspirational but real — always first person |
| **Platforms** | Instagram, TikTok, Facebook |

---

## Posting Schedule

| Day | Content Theme | Post Time (CST) | UTC Equivalent |
|-----|--------------|-----------------|----------------|
| Monday | Pilates or Lagree fitness content | 6:00 AM | 12:00 PM UTC |
| Wednesday | Modeling photos or editorial content | 12:00 PM | 18:00 PM UTC |
| Friday | Lifestyle or mixed content | 6:00 PM | 00:00 AM UTC+1 |

---

## Step 1: Connect Your Accounts (Do This First)

### 1a. Get Your Composio API Key

1. Go to [platform.composio.dev](https://platform.composio.dev)
2. Sign up for a free account
3. Copy your API key from the dashboard

### 1b. Set Your API Key

```bash
export COMPOSIO_API_KEY="your-composio-api-key-here"
```

Add it to your shell profile to make it permanent:

```bash
echo 'export COMPOSIO_API_KEY="your-key"' >> ~/.zshrc   # macOS/zsh
echo 'export COMPOSIO_API_KEY="your-key"' >> ~/.bashrc  # Linux/bash
```

### 1c. Install Dependencies

```bash
pip install composio anthropic python-dotenv
```

### 1d. Connect Instagram

```bash
python connect_accounts.py --platform instagram
```

This opens a browser link. Log in with your Instagram credentials and grant access. Say "connected" when done.

### 1e. Connect Facebook

```bash
python connect_accounts.py --platform facebook
```

> **Note:** Connect the Facebook Page, not a personal profile. Facebook's API only supports Pages for scheduled publishing.

### 1f. Connect TikTok

```bash
python connect_accounts.py --platform tiktok
```

---

## Step 2: Caption Templates by Day

Claude will generate captions in Alyssa's voice using these templates as guidance.

### Monday — Fitness (Pilates / Lagree)

> "Reformed and focused. [specific detail about today's workout or move]. This is what discipline looks like at 6am — and I wouldn't trade it. [motivational close]. #Pilates #Lagree #ElPasoFitness #MorningMoves"

### Wednesday — Modeling / Editorial

> "[Scene-setting line about the shoot or look]. I [what you did/felt]. [Reflection on the process or the image]. [Empowering close]. #EditorialFashion #ElPaso #ModelLife #Confidence"

### Friday — Lifestyle / Mixed

> "[Personal, grounded opener — what the week felt like]. [One thing that kept you going or stood out]. [Invitation or relatable close for the audience]. #ElPasoLife #FridayFeels #FitnessAndFashion"

---

## Step 3: Run the Automation

### Schedule a single post right now

```bash
python post_scheduler.py \
  --day monday \
  --caption "Your caption here" \
  --image /path/to/your/image.jpg \
  --platforms instagram facebook tiktok
```

### Run the weekly scheduler (generates + queues all 3 posts)

```bash
python weekly_scheduler.py
```

This will:
1. Detect the next Mon/Wed/Fri
2. Prompt for content (or use provided media)
3. Generate captions in Alyssa's voice using Claude
4. Schedule posts at the correct CST times on all platforms

---

## Core Workflows

### Instagram — Schedule a Post

**Tool:** `INSTAGRAM_CREATE_PHOTO_POST` or `INSTAGRAM_CREATE_VIDEO_POST`

| Parameter | Value |
|-----------|-------|
| `image_url` | Public URL of your photo |
| `caption` | Generated caption (first-person, brand voice) |
| `scheduled_publish_time` | Unix UTC timestamp |

### Facebook — Schedule a Post

**Tool:** `FACEBOOK_CREATE_POST`

| Parameter | Value |
|-----------|-------|
| `page_id` | Your Facebook Page ID |
| `message` | Caption text |
| `published` | `false` |
| `scheduled_publish_time` | Unix UTC timestamp |

### TikTok — Upload Video

**Tool:** `TIKTOK_CREATE_VIDEO` or `TIKTOK_UPLOAD_VIDEO`

| Parameter | Value |
|-----------|-------|
| `video_url` | URL to your video file |
| `caption` | Short caption with hashtags |
| `scheduled_time` | Unix UTC timestamp (if scheduling supported) |

---

## Caption Generation Prompt

When asking Claude to generate a caption, use:

```
Write an Instagram/TikTok/Facebook caption for Alyssa, a fitness model and creator in El Paso, Texas.
Day: [Monday/Wednesday/Friday]
Theme: [Pilates session / Editorial shoot / Lifestyle moment]
Context: [2-3 sentences describing the specific content]

Requirements:
- First person, as Alyssa
- Tone: confident, disciplined, aspirational but real
- Include 4-6 relevant hashtags
- End with a line that connects with the audience
- Keep it under 150 words
```

---

## Known Pitfalls

| Pitfall | Fix |
|---------|-----|
| Facebook requires a Page, not a personal account | Connect your Facebook Page specifically |
| Instagram scheduling requires a Creator or Business account | Switch to Creator account in Instagram settings first |
| TikTok API has limited scheduling support | TikTok posts may need manual publish; the script will queue them |
| Unix timestamps must be UTC | The scripts handle CST→UTC conversion automatically |
| Instagram doesn't allow caption edits after publishing | Review captions in the draft step before scheduling |

---

## Quick Reference: CST to UTC

| Day | CST Post Time | UTC Time |
|-----|--------------|----------|
| Monday | 6:00 AM CST | 12:00 PM UTC |
| Wednesday | 12:00 PM CST | 6:00 PM UTC |
| Friday | 6:00 PM CST | 12:00 AM UTC (next day) |

---

*Powered by [Composio](https://composio.dev)*
