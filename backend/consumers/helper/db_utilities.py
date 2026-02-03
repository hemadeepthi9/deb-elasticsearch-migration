from backend.consumers.services.mysql_connection import MysqlDBConnection


class DBUtility:
    """
    Database utility for news consumer operations.
    Kept separate from DEB operations.
    """
    
    def __init__(self, db_name="default"):
        self.db_conn = MysqlDBConnection(db_name)

    def news_by_id(self, news_id):
        "fetch news details by news id"
        query = "select * from cnext_news where id={}".format(news_id)
        data = self.db_conn.database_fetch_operation(query)
        if len(data) > 0:
            return data
        else:
            return None

    def author_details(self, author_id):
        "fetch author details by author id"
        query = "select * from users where uid={}".format(author_id)
        data = self.db_conn.database_fetch_operation(query)
        if len(data) > 0:
            return data
        else:
            return None

    def update_author_news(self, news_id, author):
        "updates author name on news"
        query = "Update cnext_news SET author_name=%s  where id=%s"
        values = (author, news_id)
        data = self.db_conn.database_update_operation(
            query, values, commit=True
        )
        return data
