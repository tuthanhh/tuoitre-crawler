from abc import ABC, abstractmethod
from typing import List, Dict, Any
import os


class BaseCrawler(ABC):
    def __init__(self) -> None:
        super().__init__()
        # Folder for storing different types of data
        os.makedirs("data", exist_ok=True)

    @abstractmethod
    def get_base_url(self) -> str:
        """
        Abstract method to get the base URL of the website to crawl.

        :return: Base URL as a string.
        """
        pass

    @abstractmethod
    def get_categories(self) -> List[str]:
        """
        Abstract method to get a list of categories to crawl.

        :return: List of category names.
        """
        pass

    @abstractmethod
    def get_category_url(self, category: str) -> str:
        """
        Abstract method to get the full URL for a given category.

        :param category: Category name.
        :return: Full URL of the category.
        """
        pass

    @abstractmethod
    def get_post_links(self, url: str, max_posts: int) -> List[str]:
        """
        Abstract method to get post links from a category URL.

        :param url: URL of the category to crawl.
        :param max_posts: Maximum number of post links to retrieve.
        :return: List of post URLs.
        """
        pass

    @abstractmethod
    def parse_post(self, url: str) -> Dict[str, Any]:
        """
        Abstract method to parse a post and extract relevant data.

        :param url: URL of the post to parse.
        :return: Dictionary containing extracted post data.
        """
        pass

    @abstractmethod
    def get_comments(self, url: str) -> List[Dict[str, Any]]:
        """
        Abstract method to get comments from a post URL.

        :param url: URL of the post to get comments from.
        :return: List of dictionaries containing comment data.
        """
        pass
