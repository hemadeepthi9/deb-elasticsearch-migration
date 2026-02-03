# writing new unit test cases here

from django.test.client import Client

from .base import BaseTest


class NewsControllerTestCase(BaseTest):
    "unit test class to test the news apis"

    def __init__(self, *args, **kwargs):
        BaseTest.__init__(self, *args, **kwargs)
        self.client = Client()

    def test_homepage_api(self):
        "test method to test the news homepage api"
        domain = ""
        flag = 1
        news_homepage_response = self.client.get("/api/1/news-homepage")
        self.assertEqual(news_homepage_response.status_code, 200)
