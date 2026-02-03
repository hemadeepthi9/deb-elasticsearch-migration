# writing new unit test cases here

from backend.apps.mainsite.models.article_model import News
from backend.apps.mainsite.models.category_relation_model import *
from backend.apps.mainsite.models.domain_model import *
from backend.apps.mainsite.models.exam_model import *
from backend.apps.mainsite.models.product_mapping_model import *
from backend.apps.mainsite.models.question_model import *
from backend.apps.mainsite.models.ranking_model import *
from backend.apps.mainsite.models.trending_search_model import *
from backend.apps.mainsite.models.url_alias_model import *
from .base import BaseTest


class NewsModelTestCase(BaseTest):
    "unit test class to test the news models"

    def __init__(self, *args, **kwargs):
        BaseTest.__init__(self, *args, **kwargs)

    def test_post_save_news(self):
        """News are saving correctly"""
        news = News.objects.create(language_id=44)
        news.save()
        self.assertEqual(news.language_id, 44)

    def test_fetch_news(self):
        """News are fetching correctly"""
        news = News.objects.all().first()
        self.assertEqual(news.language_id, 44)
