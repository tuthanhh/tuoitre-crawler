from crawler.base import BaseCrawler


class _DummyCrawler(BaseCrawler):
    """Minimal concrete crawler for exercising BaseCrawler logic."""

    def get_base_url(self):
        return "https://example.com"

    def get_categories(self):
        return ["category1", "category2"]

    def get_category_url(self, category: str):
        return f"https://example.com/{category}"

    def get_post_links(self, url: str, max_posts: int):
        return []

    def get_comments(self, url: str):
        return []

    def parse_post(self, url: str):
        return {}


tested_url = "https://tuoitre.vn/cong-ty-dang-ky-luat-thuc-tap-sinh-len-mang-gay-xon-xao-20251129095532354.htm"

tested_post = {
    "content": {
        "body": [
            {
                "type": "image",
                "src": "https://cdn2.tuoitre.vn/thumb_w/730/471584752817336320/2025/11/29/base64-1764397853764166406804.jpeg",
                "alt": "Indonesia - Ảnh 1.",
                "caption": "Tổng lãnh sự Indonesia tại TP.HCM Carolina Tinangon phát biểu khai mạc hội nghị sáng 29-11 - Ảnh: NGỌC ĐỨC",
            },
            {
                "type": "paragraph",
                "text": "Sáng 29-11, Tổng lãnh sự quán Indonesia tại TP.HCM tổ chức Hội nghị kết nối du lịch giữa doanh nghiệp Việt Nam và Indonesia tại khách sạn Sheraton (phường Sài Gòn).",
            },
        ]
    },
    "audio": "https://tts.mediacdn.vn/2025/11/29/tuoitre-nu-1-20251129133042569.m4a",
}
