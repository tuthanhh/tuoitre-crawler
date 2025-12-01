import json
from pathlib import Path

from crawler import TuoiTreCrawler
from tqdm import tqdm
from resources_handling.resources import ResourceDownloader


def main() -> None:
    crawler = TuoiTreCrawler()
    categories = crawler.get_categories()
    posts: list[dict] = []

    print("Starting crawling...")
    print("Getting metadata for posts...")
    for category in tqdm(categories, desc="Categories", unit="category"):
        category_url = crawler.get_category_url(category)
        print(f"Category: {category} - URL: {category_url}")

        post_links = crawler.get_post_links(category_url, max_posts=5)
        print(f"  Found {len(post_links)} post links.")

        for post_link in tqdm(
            post_links, desc=f"Posts in {category}", unit="post", leave=False
        ):
            tqdm.write(f"    Post URL: {post_link}")
            post_data = crawler.parse_post(post_link)
            if post_data:
                post_data["comments"] = crawler.get_comments(post_link)
                posts.append(post_data)

    output_path = Path("data/posts.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(posts, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Saved {len(posts)} posts to {output_path}")
    print("Downloading resources...")

    downloader = ResourceDownloader(
        posts_path=output_path,
        media_root=Path("data/resources"),
    )
    downloader.run()

    crawler.close()


if __name__ == "__main__":
    main()
