from crawler.base import BaseCrawler
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException,
)
from urllib.parse import urljoin
from pathlib import Path
import requests


class TuoiTreCrawler(BaseCrawler):
    def __init__(self) -> None:
        super().__init__()
        self.base_url = "https://tuoitre.vn"

        opts = Options()
        opts.add_argument("--headless=new")  # drop if you want to watch it
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        self.driver = webdriver.Chrome(options=opts)

    def get_base_url(self) -> str:
        return self.base_url

    def get_categories(self) -> List[str]:
        return [
            "thoi-su",
            # "the-gioi",
            "kinh-te",
            "giao-duc",
            "van-hoa",
            # "the-thao",
            # "giai-tri",
            # "phap-luat",
            # "doi-song",
            # "khoa-hoc",
            # "so-hoa",
            # "du-lich",
        ]

    def get_category_url(self, category: str) -> str:
        return f"{self.base_url}/{category}.htm"

    def get_post_links(self, url: str, max_posts: int = 20) -> list[str]:
        self.driver.get(url)

        # wait until Vue renders the article boxes
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "div.box-category a.box-category-link-title")
            )
        )

        links = []
        anchors = self.driver.find_elements(
            By.CSS_SELECTOR, "div.box-category a.box-category-link-title"
        )
        for a in anchors:
            href = a.get_attribute("href")
            if href:
                links.append(urljoin(self.base_url, href))
            if len(links) >= max_posts:
                break
        return links

    def parse_post(self, url: str) -> Dict[str, Any]:
        self.driver.get(url)
        try:
            # Try to wait for the main content
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.detail__main"))
            )

        except TimeoutException:
            print(f"\n[!] Skipped {url}: Timed out or invalid layout.")
            return None  # Return None so the main loop knows this failed
        except Exception as e:
            print(f"\n[!] Error processing {url}: {e}")
            return None

        result = {}
        ## ID
        post_id = url.rstrip(".htm").split("-")[-1]
        result["id"] = post_id
        ## Category
        category_elem = self.driver.find_element(By.CSS_SELECTOR, "div.detail-cate")
        category_link = category_elem.find_element(By.TAG_NAME, "a")
        result["category"] = {
            "name": category_link.text.strip(),
            "href": urljoin(self.base_url, category_link.get_attribute("href")),
        }

        ## Title
        result["title"] = self.driver.find_element(
            By.CSS_SELECTOR, "h1.detail-title"
        ).text

        ## Authors
        author_container = self.driver.find_element(By.CSS_SELECTOR, "div.author-info")
        author_links = author_container.find_elements(By.TAG_NAME, "a")
        result["authors"] = [
            {"name": link.text.strip(), "href": link.get_attribute("href")}
            for link in author_links
            if link.text.strip()
        ]

        ## Published date
        time_block = self.driver.find_element(
            By.CSS_SELECTOR, "div.detail-time [data-role='publishdate']"
        )
        raw_publish = time_block.text.strip()  # "30/11/2025 10:14 GMT+7"
        result["published_time"] = raw_publish

        ## Content
        result["content"] = {}
        ### Sapo
        result["content"]["sapo"] = self.driver.find_element(
            By.CSS_SELECTOR, "h2.detail-sapo[data-role='sapo']"
        ).text
        ### Body
        body_elem = self.driver.find_element(
            By.CSS_SELECTOR, "div.detail-content.afcbc-body[data-role='content']"
        )
        body_html = body_elem.get_attribute("innerHTML")
        soup = BeautifulSoup(body_html, "html.parser")

        body_blocks = []
        for node in soup.contents:
            if not getattr(node, "name", None):
                continue

            if node.name == "p":
                paragraph_text = node.get_text(strip=True)
                if paragraph_text:
                    body_blocks.append({"type": "paragraph", "text": paragraph_text})
            elif node.name == "figure":
                img = node.find("img")
                if not img or not img.get("src"):
                    continue

                caption_tag = node.find("figcaption")
                caption_text = caption_tag.get_text(strip=True) if caption_tag else ""
                body_blocks.append(
                    {
                        "type": "image",
                        "src": img["src"],
                        "alt": img.get("alt", ""),
                        "caption": caption_text,
                    }
                )
        result["content"]["body"] = body_blocks

        ## Audio
        audio_url = None
        try:
            player = self.driver.find_element(
                By.CSS_SELECTOR, "div.detail-player .audioplayer"
            )
            audio_url = player.get_attribute("data-file") or player.find_element(
                By.TAG_NAME, "audio"
            ).get_attribute("src")
        except Exception:
            pass
        result["audio"] = audio_url

        ## Reactions
        reactions = {}
        reactionInfo = self.driver.find_element(By.CSS_SELECTOR, "div.reactinfo")
        reactionInfo_html = reactionInfo.get_attribute("innerHTML")
        soup = BeautifulSoup(reactionInfo_html, "html.parser")
        for span in soup.find_all("span"):
            react_id = span.get("data-reactid")
            if not react_id:
                continue

            # Inner span tagged with data-viewreactid holds the displayed count
            value_holder = span.find("span", attrs={"data-viewreactid": True})
            if value_holder is None:
                continue

            value_text = value_holder.get_text(strip=True)
            if not value_text:
                continue

            try:
                value = int(value_text.replace(",", ""))
            except ValueError:
                value = value_text

            reactions[react_id] = value

        result["reactions"] = reactions
        return result

    def get_comments(self, url) -> List[Dict[str, Any]]:
        self.driver.get(url)
        try:
            button_locator = (By.CSS_SELECTOR, "button.commentpopupall")
            comment_button = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located(button_locator)
            )

            comment_html = comment_button.get_attribute(
                "outerHTML"
            )  # Ensure it's loaded

            soup = BeautifulSoup(comment_html, "html.parser")

            # Scroll into view and wait until it is really clickable
            self.driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});", comment_button
            )

            WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(button_locator)
            )

            print("\n[+] Clicking to load comments...", end="", flush=True)
            self.driver.execute_script("arguments[0].click();", comment_button)

        except ElementClickInterceptedException:
            print(f"\n[!] Skipped {url}: Comment button not clickable.")
            return None
        except TimeoutException:
            print(f"\n[!] Skipped {url}: May be the article has no comments.")
            return None  # Return None so the main loop knows this failed
        except Exception as e:
            print(f"\n[!] Error processing {url}: {e}")
            return None

        comment_modal_elem = self.driver.find_element(
            By.CSS_SELECTOR, "div#popupFormComment.modal__commentpopup"
        )
        comment_html = comment_modal_elem.get_attribute("innerHTML")
        print("\n[+] Retrieved comment HTML content.")
        print("\n[+] Parsing comments...", end="", flush=True)
        soup = BeautifulSoup(comment_html, "html.parser")
        comment_lists = soup.select("li.item-comment[data-parentid='0']")
        comments = []
        for item in comment_lists:
            parsed = self._parse_comment_item(item)
            if parsed:
                comments.append(parsed)
        return comments

    def _parse_comment_item(self, item: Any) -> Dict[str, Any]:
        if item is None:
            return {}

        comment_id = item.get("data-cmid")
        reply_name = item.get("data-replyname")
        timestamp_attr = item.get("data-time") or item.get("data-date")

        timeago = item.find("span", class_="timeago")
        display_time = None
        if timeago:
            display_time = timeago.get("title") or timeago.get_text(strip=True)

        content_span = item.find("span", class_="contentcomment")
        comment_text = ""
        if content_span:
            for removable in content_span.select(
                "span.sign, a[data-act='view-remain']"
            ):
                removable.decompose()

            remain_span = content_span.find("span", class_="remain")
            if remain_span:
                remain_span.attrs.pop("style", None)

            comment_text = content_span.get_text(" ", strip=True)

        vote_reacts = {}
        for col in item.select("div.wrapreact div.colreact"):
            rec_id = col.get("data-recid")
            count_tag = col.find("span", class_="num")
            if not rec_id or not count_tag:
                continue

            count_text = count_tag.get_text(strip=True)
            try:
                count = int(count_text.replace(",", ""))
            except ValueError:
                count = count_text

            vote_reacts[rec_id] = count

        replies = []
        replies_container = item.find("ul", class_="comment-rep-top")
        if replies_container:
            for child in replies_container.find_all(
                "li", class_="item-comment", recursive=False
            ):
                child_data = self._parse_comment_item(child)
                if child_data:
                    replies.append(child_data)

        return {
            "id": comment_id,
            "reply_name": reply_name,
            "date": timestamp_attr or display_time,
            "comment": comment_text,
            "vote_reacts": [
                {"reaction_id": rid, "count": count}
                for rid, count in vote_reacts.items()
            ],
            "replies": replies,
        }

    def close(self) -> None:
        self.driver.quit()
