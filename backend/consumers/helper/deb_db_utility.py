"""
DEB-Specific Database Utility for Raw SQL Operations.
Used by both DEB app APIs and DEB-related consumer operations.
"""

from backend.consumers.services.mysql_connection import MysqlDBConnection


class DebDBUtility:
    """
    DEB-specific raw SQL database utility.
    
    Features:
    - Raw SQL queries for DEB operations only
    - Connection pooling via MysqlDBConnection
    - Master/slave database support
    - Used by DEB APIs and DEB consumer helper
    """
    
    def __init__(self, db_name="slave"):
        """
        Initialize database connection.
        
        Args:
            db_name: "default" (master) or "slave" (read replica)
        """
        self.db_conn = MysqlDBConnection(db_name)
    
    
    # ═══════════════════════════════════════════════════════
    # DEB NEWS QUERIES
    # ═══════════════════════════════════════════════════════
    
    def get_news_by_category_ids(self, category_ids, limit=None):
        """
        Get DEB news by category IDs.
        
        Replaces:
            News.objects.filter(category_relation_id__in=category_ids, ...)
        
        Returns:
            list: List of news dicts
        """
        # Build SQL with IN clause
        placeholders = ','.join(['%s'] * len(category_ids))
        
        query = f"""
            SELECT 
                id, title, slug, image, author_name, 
                sub_heading, read_time
            FROM cnext_news
            WHERE category_relation_id IN ({placeholders})
              AND type = %s
              AND newsletter_status = %s
              AND language_id = %s
              AND status = %s
              AND (is_deb_interview IS NULL OR is_deb_interview = 0)
            ORDER BY 
                CASE WHEN newsletter_weight IS NULL THEN 1 ELSE 0 END,
                newsletter_weight ASC,
                published DESC
        """
        
        # Add LIMIT if specified
        if limit:
            query += f" LIMIT {limit}"
        
        # Build values tuple
        values = tuple(category_ids) + ('news_domain', True, 44, 'published')
        
        # Execute query
        results = self.db_conn.database_fetch_operation(
            query, 
            values, 
            return_all=True
        )
        
        return results if results else []
    
    
    def get_interviews(self, limit=None):
        """
        Get DEB interview news.
        
        Replaces:
            News.objects.filter(is_deb_interview=True, ...)
        """
        query = """
            SELECT 
                n.id, n.title, n.slug, n.image, n.author_name,
                n.sub_heading, n.read_time, n.video_url, n.video_caption, 
                d.interviewee_name, CONCAT(d.interviewee_designation, ', ', d.interviewee_institution) AS interviewee_detail
            FROM cnext_news n
            LEFT JOIN debinterview d 
            ON d.entity_id = n.id
            WHERE  
                n.type = %s
                AND n.newsletter_status = %s
                AND n.language_id = %s
                AND n.status = %s
                AND n.is_deb_interview = 1
            ORDER BY 
                n.newsletter_weight IS NULL,
                n.newsletter_weight,
                n.published DESC
        """
        
        if limit:
            query += f" LIMIT {limit}"
        
        values = ('news_domain', True, 44, 'published')
        
        results = self.db_conn.database_fetch_operation(
            query,
            values,
            return_all=True
        )
        
        return results if results else []
    
    
    def get_news_by_slug(self, slug):
        """
        Get single DEB news detail by slug.
        
        Replaces:
            News.objects.filter(slug=slug, ...).first()
        """
        query = """
            SELECT 
                id, title, story, caption, category_relation_id,
                author_name, image, sub_heading, read_time,
                is_deb_interview, video_url, video_caption
            FROM cnext_news
            WHERE slug = %s
              AND type = %s
              AND newsletter_status = %s
              AND language_id = %s
              AND status = %s
            LIMIT 1
        """
        
        values = (slug, 'news_domain', True, 44, 'published')
        
        result = self.db_conn.database_fetch_operation(query, values)
        
        return result if result else None
    
    
    def get_hero_and_quick_round_news(self, limit=5):
        """
        Get DEB news for hero section.
        
        Replaces:
            News.objects.filter(...).values(...)[:limit]
        """
        query = """
            SELECT 
                id, title, slug, caption, author_name,
                image, sub_heading, read_time
            FROM cnext_news
            WHERE type = %s
              AND newsletter_status = %s
              AND language_id = %s
              AND status = %s
            ORDER BY published DESC
            LIMIT %s
        """
        
        values = ('news_domain', True, 44, 'published', limit)
        
        results = self.db_conn.database_fetch_operation(
            query,
            values,
            return_all=True
        )
        
        return results if results else []
    
    
    def has_news_for_category_ids(self, category_ids):
        """
        Check if any DEB news exists for category IDs.
        
        Replaces:
            News.objects.filter(...).exists()
        """
        placeholders = ','.join(['%s'] * len(category_ids))
        
        query = f"""
            SELECT 1
            FROM cnext_news
            WHERE category_relation_id IN ({placeholders})
              AND type = %s
              AND newsletter_status = %s
              AND language_id = %s
              AND status = %s
              AND (is_deb_interview IS NULL OR is_deb_interview = 0)
            LIMIT 1
        """
        
        values = tuple(category_ids) + ('news_domain', True, 44, 'published')
        
        result = self.db_conn.database_fetch_operation(query, values)
        
        return bool(result)
    
    
    def has_interviews(self):
        """
        Check if any DEB interviews exist.
        """
        query = """
            SELECT 1
            FROM cnext_news
            WHERE type = %s
              AND newsletter_status = %s
              AND language_id = %s
              AND status = %s
              AND is_deb_interview = 1
            LIMIT 1
        """
        
        values = ('news_domain', True, 44, 'published')
        
        result = self.db_conn.database_fetch_operation(query, values)
        
        return bool(result)
    
    
    def get_news_category_ids(self, all_category_ids):
        """
        Get DEB category IDs that have published news.
        
        Args:
            all_category_ids: Set of all possible category IDs
        
        Returns:
            set: Category IDs with news
        """
        placeholders = ','.join(['%s'] * len(all_category_ids))
        
        query = f"""
            SELECT DISTINCT category_relation_id
            FROM cnext_news
            WHERE category_relation_id IN ({placeholders})
              AND type = %s
              AND newsletter_status = %s
              AND language_id = %s
              AND status = %s
              AND (is_deb_interview IS NULL OR is_deb_interview = 0)
        """
        
        values = tuple(all_category_ids) + ('news_domain', True, 44, 'published')
        
        results = self.db_conn.database_fetch_operation(
            query,
            values,
            return_all=True
        )
        
        return set(row['category_relation_id'] for row in results) if results else set()
    
    
    # ═══════════════════════════════════════════════════════
    # DEB EBOOK (REPORTS) QUERIES
    # ═══════════════════════════════════════════════════════
    
    def get_reports(self, limit=None):
        """
        Get DEB reports/ebooks.
        
        Replaces:
            Ebook.objects.filter(is_deb_report=True, ...)
        """
        query = """
            SELECT 
                id, title, description, image_upload,
                pdf_upload, no_of_pages, key_takeaways, updated
            FROM cnext_ebook
            WHERE status = %s
              AND language_id = %s
              AND is_deb_report = 1
            ORDER BY  
                deb_weight IS NULL,
                deb_weight ASC,
                updated DESC
        """
        
        if limit:
            query += f" LIMIT {limit}"
        
        values = ('Published', 44)
        
        results = self.db_conn.database_fetch_operation(
            query,
            values,
            return_all=True
        )
        
        return results if results else []
    
    
    def has_reports(self):
        """
        Check if any DEB reports exist.
        """
        query = """
            SELECT 1
            FROM cnext_ebook
            WHERE status = %s
              AND language_id = %s
              AND is_deb_report = 1
            LIMIT 1
        """
        
        values = ('Published', 44)
        
        result = self.db_conn.database_fetch_operation(query, values)
        
        return bool(result)
