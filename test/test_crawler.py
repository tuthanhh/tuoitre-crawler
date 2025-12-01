from crawler.base import BaseCrawler
from crawler.tuoitre import TuoiTreCrawler
from test.conftest import tested_url


def test_get_category_url_formats_path():
    crawler = TuoiTreCrawler()

    assert crawler.get_category_url("kinh-doanh") == "https://tuoitre.vn/kinh-doanh.htm"


def test_tuoitre_crawler_inherits_base_properties():
    crawler = TuoiTreCrawler()

    assert isinstance(crawler, BaseCrawler)
    assert crawler.base_url == "https://tuoitre.vn"


def test_tuoitre_crawler_get_categories():
    crawler = TuoiTreCrawler()
    categories = crawler.get_categories()

    expected_categories = [
        "thoi-su",
        "the-gioi",
        "kinh-te",
        "giao-duc",
        "van-hoa",
        "the-thao",
        "giai-tri",
        "phap-luat",
        "doi-song",
        "khoa-hoc",
        "so-hoa",
        "du-lich",
    ]

    assert categories == expected_categories


def test_tuoitre_crawler_get_base_url():
    crawler = TuoiTreCrawler()
    assert crawler.get_base_url() == "https://tuoitre.vn"


def test_tuoitre_crawler_get_real_post_links():
    crawler = TuoiTreCrawler()
    category_url = crawler.get_category_url("phap-luat")
    post_links = crawler.get_post_links(category_url, max_posts=20)

    assert isinstance(post_links, list)

    for link in post_links:
        print(link)
        assert link.startswith("https://tuoitre.vn/")


def test_tuoitre_crawler_parse_post():
    crawler = TuoiTreCrawler()
    post_data = crawler.parse_post(tested_url)
    print(post_data)

    assert isinstance(post_data, dict)

    crawler.close()


def test_tuoitre_crawler_get_comments():
    crawler = TuoiTreCrawler()
    comments = crawler.get_comments(tested_url)

    print(comments)

    assert isinstance(comments, list)
    assert len(comments) > 0
    assert all(isinstance(comment, dict) for comment in comments)

    crawler.close()
