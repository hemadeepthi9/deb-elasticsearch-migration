"""
DEB App Serializers

This module contains serializers for formatting DEB API responses.
"""

from backend.apps.deb.constants import get_image_url, get_category_slug_for_news, get_pdf_url


class DebNewsSerializer:
    """
    Serializer for DEB news items.
    """
    
    @staticmethod
    def serialize_news_list(news_list, include_image=True):
        """
        Serialize a list of news items.
        """
        result = []
        for news in news_list:
            item = dict(news)
            if include_image and item.get('image'):
                item['image'] = get_image_url(item['image'])
            elif not include_image:
                item.pop('image', None)
            result.append(item)
        return result
    
    @staticmethod
    def serialize_news_detail(news_detail):
        """
        Serialize news detail with story processing.
        """
        if not news_detail:
            return None
        
        item = dict(news_detail)
        
        # Process image URL
        if item.get('image'):
            item['image'] = get_image_url(item['image'])
        
        # Process story content
        if item.get('story'):
            story = item["story"]
            story = story.replace("[Also Read]", "<strong class='also_read_news'>Also read")
            story = story.replace("[/Also Read]", "</strong>")
            story = story.replace("[Q]", "<strong class='question_class'>")
            story = story.replace("[/Q]", "</strong>")
            item["story"] = story
        
        return item
    
    @staticmethod
    def serialize_hero_news(news_item):
        """
        Serialize hero news with image.
        """
        if not news_item:
            return None
        
        item = dict(news_item)
        if item.get('image'):
            item['image'] = get_image_url(item['image'])
        return item
    
    @staticmethod
    def serialize_quick_round_news(news_list):
        """
        Serialize quick round news without images.
        """
        result = []
        for news in news_list:
            item = dict(news)
            item.pop('image', None)
            result.append(item)
        return result


class DebReportSerializer:
    """
    Serializer for DEB reports/ebooks.
    """
    
    @staticmethod
    def serialize_reports(reports_list):
        """
        Serialize a list of reports with formatted dates.
        """
        result = []
        for report in reports_list:
            item = dict(report)
            
            # Format date
            if item.get("updated"):
                item["date_of_upload"] = item["updated"].strftime("%b %Y")
            else:
                item["date_of_upload"] = None
            
            # Process image URL
            if item.get('image_upload'):
                item['image_upload'] = get_image_url(item['image_upload'])

            # Process pdf URL
            if item.get('pdf_upload'):
                item['pdf_upload'] = get_pdf_url(item['pdf_upload'])
            
            result.append(item)
        return result
