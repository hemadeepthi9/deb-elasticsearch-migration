"""
Django Signals for DEB Job Opening Elasticsearch Sync

This module contains signal handlers to automatically sync job openings
to Elasticsearch when they are created, updated, or deleted in the database.
"""

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from backend.apps.mainsite.models.job_opening_model import DEBJobOpening
from backend.apps.deb.constants import get_image_url
from django.db.models import F
import logging

logger = logging.getLogger(__name__)

# Import Elasticsearch client and utilities
try:
    from elasticsearch import Elasticsearch
    from backend.apps.deb_jobs.es_sync import INDEX_NAME, JOB_TYPE_MAP
    
    es = Elasticsearch("http://localhost:9200")
    ES_AVAILABLE = True
except Exception as e:
    logger.warning(f"Elasticsearch not available: {e}")
    ES_AVAILABLE = False


def serialize_job_for_es(job_instance):
    """
    Serialize a DEBJobOpening instance for Elasticsearch.
    
    Args:
        job_instance: DEBJobOpening model instance
        
    Returns:
        Dictionary with fields ready for Elasticsearch
    """
    job_data = {
        "id": job_instance.id,
        "company_id": job_instance.company_id,
        "job_profile_id": job_instance.job_profile_id,
        "job_type": job_instance.job_type,
        "location_id": job_instance.location_id,
        "application_link": job_instance.application_link,
        "status": job_instance.status,
        "weight": job_instance.weight,
        "updated_at": job_instance.updated_at.isoformat() if job_instance.updated_at else None,
        "created_at": job_instance.created_at.isoformat() if job_instance.created_at else None,
    }
    
    # Get related fields
    if job_instance.company:
        job_data["company_name"] = job_instance.company.name
        if job_instance.company.logo:
            job_data["company_logo"] = get_image_url(job_instance.company.logo)
    
    if job_instance.job_profile:
        job_data["job_title"] = job_instance.job_profile.title
    
    if job_instance.location:
        job_data["loc_string"] = job_instance.location.loc_string
    
    # Add job_type_display based on job_type choice
    job_type = job_data.get("job_type")
    if job_type and job_type in JOB_TYPE_MAP:
        job_data["job_type_display"] = JOB_TYPE_MAP.get(job_type, "")
    else:
        job_data["job_type_display"] = ""
    
    return job_data


@receiver(post_save, sender=DEBJobOpening)
def sync_job_to_elasticsearch(sender, instance, created, **kwargs):
    """
    Signal handler to sync job to Elasticsearch when created or updated.
    
    Args:
        sender: The model class (DEBJobOpening)
        instance: The model instance being saved
        created: Boolean indicating if this is a new record
    """
    if not ES_AVAILABLE:
        logger.debug("Elasticsearch not available, skipping sync")
        return
    
    try:
        # Only sync published jobs with application link
        if instance.status != 1 or not instance.application_link:
            # If job is unpublished, delete from ES
            try:
                es.delete(index=INDEX_NAME, id=instance.id)
                logger.info(f"Deleted unpublished job {instance.id} from Elasticsearch")
            except:
                pass
            return
        
        # Serialize and index the job
        job_data = serialize_job_for_es(instance)
        
        es.index(
            index=INDEX_NAME,
            id=instance.id,
            document=job_data
        )
        
        action = "Created" if created else "Updated"
        logger.info(f"{action} job {instance.id} in Elasticsearch")
        
    except Exception as e:
        logger.error(f"Error syncing job {instance.id} to Elasticsearch: {e}")


@receiver(post_delete, sender=DEBJobOpening)
def delete_job_from_elasticsearch(sender, instance, **kwargs):
    """
    Signal handler to delete job from Elasticsearch when deleted from database.
    
    Args:
        sender: The model class (DEBJobOpening)
        instance: The model instance being deleted
    """
    if not ES_AVAILABLE:
        logger.debug("Elasticsearch not available, skipping delete")
        return
    
    try:
        es.delete(index=INDEX_NAME, id=instance.id)
        logger.info(f"Deleted job {instance.id} from Elasticsearch")
    except Exception as e:
        logger.error(f"Error deleting job {instance.id} from Elasticsearch: {e}")

