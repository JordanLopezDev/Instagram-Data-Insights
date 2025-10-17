import requests
import pandas as pd
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone

# Load environment variables
load_dotenv()

ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")
IG_USER_ID = os.getenv("IG_USER_ID")
BASE_URL = "https://graph.instagram.com"

# Fetch all media
def get_all_media():
    url = f"{BASE_URL}/{IG_USER_ID}/media"
    params = {
        "fields": "id,caption,media_type,media_url,permalink,timestamp,like_count,comments_count",
        "access_token": ACCESS_TOKEN,
        "limit": 100
    }

    all_media = []

    # Fetch call
    while url:
        response = requests.get(url, params=params)
        data = response.json()

        if "data" not in data:
            print("Error fetching media:", data)
            break

        all_media.extend(data["data"])
        url = data.get("paging", {}).get("next", None)
        params = {}  # clear params after first call

    print(f"\n✅ Total posts fetched: {len(all_media)}")
    return all_media


# Filter media from last 3 months (with timezone fix)
def filter_last_3_months(media_data):
    three_months_ago = datetime.now(timezone.utc) - timedelta(days=90)
    filtered = []

    for m in media_data:
        try:
            post_time = datetime.fromisoformat(m["timestamp"].replace("Z", "+00:00"))
            if post_time > three_months_ago:
                filtered.append(m)
        except Exception as e:
            print(f"⚠️ Skipping post due to timestamp error: {e}")

    print(f"📆 Posts in last 3 months: {len(filtered)} (filtered out {len(media_data) - len(filtered)})")
    return filtered


# Create DataFrame
def create_dataframe(media_data):
    df = pd.DataFrame(media_data)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['engagement'] = df['like_count'] + df['comments_count']
    return df


# Compare content types
#this is creating a sequel like grouping .groupby
def compare_content_types(df):
    comparison = (
        df.groupby('media_type')[['like_count', 'comments_count', 'engagement']]
        .mean()
        .reset_index()
        .round(2)
    )

    print("\n📸 Content Type Performance (Last 3 Months)\n")
    for _, row in comparison.iterrows():
        print(f"Type: {row['media_type']}")
        print(f"→ Average Likes: {row['like_count']}")
        print(f"→ Average Comments: {row['comments_count']}")
        print(f"→ Average Engagement: {row['engagement']}\n")

    return comparison


# Print summary
def print_summary(df):
    print("\n📊 Alamar Cosmetics Instagram Insights (Last 3 Months) 📊\n")
    print(f"Total posts analyzed: {len(df)}")
    print(f"Average likes per post: {df['like_count'].mean():.2f}")
    print(f"Average comments per post: {df['comments_count'].mean():.2f}")
    print(f"Average engagement per post: {df['engagement'].mean():.2f}\n")

    print("🔥 Top 5 Most Liked Posts 🔥")
    top_posts = df.sort_values(by='like_count', ascending=False).head(5)
    for _, row in top_posts.iterrows():
        print(f"\nPost ID: {row['id']}")
        print(f"Likes: {row['like_count']}, Comments: {row['comments_count']}")
        print(f"Caption: {row['caption'][:100] if row['caption'] else 'No caption'}...")
        print(f"Posted on: {row['timestamp'].date()}")
        print(f"Type: {row['media_type']}")
        print(f"Post Link: {row['permalink']}\n")


# Main program
def main():
    media_data = get_all_media()
    if not media_data:
        print("No media data available.")
        return

    last_3_months = filter_last_3_months(media_data)
    if not last_3_months:
        print("No posts found in the last 3 months.")
        return

    df = create_dataframe(last_3_months)
    print_summary(df)
    compare_content_types(df)


if __name__ == "__main__":
    main()
