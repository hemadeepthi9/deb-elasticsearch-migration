from django.db import connection
from django.test import TestCase

from backend.apps.mainsite.models.article_model import *
from backend.apps.mainsite.models.category_relation_model import *
from backend.apps.mainsite.models.domain_model import *
from backend.apps.mainsite.models.exam_model import *
from backend.apps.mainsite.models.product_mapping_model import *
from backend.apps.mainsite.models.question_model import *
from backend.apps.mainsite.models.ranking_model import *
from backend.apps.mainsite.models.trending_search_model import *
from backend.apps.mainsite.models.url_alias_model import *


class BaseTest(TestCase):
    databases = "__all__"

    def __init__(self, *args, **kwargs):
        TestCase.__init__(self, *args, **kwargs)

    def setUp(self):
        print("Base.setUp()")
        super().setUp()

        with connection.schema_editor() as schema_editor:
            in_atomic_block = schema_editor.connection.in_atomic_block
            schema_editor.connection.in_atomic_block = False
            try:
                schema_editor.create_model(News)
            finally:
                schema_editor.connection.in_atomic_block = in_atomic_block

            if (
                News._meta.db_table
                not in connection.introspection.table_names()
            ):
                raise ValueError(
                    "Table `{table_name}` is missing in test database.".format(
                        table_name=News._meta.db_table
                    )
                )

    def tearDown(self):
        print("Base.tearDown()")
        super().tearDown()

        with connection.schema_editor() as schema_editor:
            schema_editor.delete_model(News)
