from elasticsearch import Elasticsearch, helpers # type: ignore
from backend.apps.mainsite.models.job_opening_model import DEBJobOpening
from backend.apps.deb.constants import get_image_url
from django.db.models import F # type: ignore

es = Elasticsearch("http://localhost:9200")

# Elasticsearch index name
INDEX_NAME = "deb_jobs"

# Job type mapping (consistent with DEBJobOpening model)
JOB_TYPE_MAP = {
    1: "Full Time",
    2: "Part Time",
    3: "Contract",
    4: "Remote",
}

# Index mapping for deb_jobs
INDEX_MAPPING = {
    "mappings": {
        "properties": {
            "id": {"type": "integer"},
            "company_id": {"type": "integer"},
            "company_name": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
            "company_logo": {"type": "keyword"},
            "job_title": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
            "job_profile_id": {"type": "integer"},
            "job_type": {"type": "integer"},
            "job_type_display": {"type": "keyword"},
            "location_id": {"type": "integer"},
            "loc_string": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
            "application_link": {"type": "keyword"},
            "status": {"type": "integer"},
            "weight": {"type": "integer"},
            "updated_at": {"type": "date"},
            "created_at": {"type": "date"},
        }
    },
    "settings": {
        "number_of_shards": 1,
        "number_of_replicas": 0
    }
}


def create_index():
    """Create the Elasticsearch index with mapping if it doesn't exist."""
    if es.indices.exists(index=INDEX_NAME):
        # Delete existing index to apply new mapping
        es.indices.delete(index=INDEX_NAME)
        print(f"Deleted existing index '{INDEX_NAME}'")
    
    es.indices.create(index=INDEX_NAME, body=INDEX_MAPPING)
    print(f"Index '{INDEX_NAME}' created successfully!")


def sync_jobs_to_es():
    """
    Sync all job listings to Elasticsearch.
    This function syncs all fields needed for job listing, search, and filtering.
    """
    # First create the index with mapping
    create_index()
    
    # Get all published jobs with required fields
    qs = (
        DEBJobOpening.objects
        .filter(status=1, application_link__isnull=False)
        .exclude(application_link="")
        .annotate(
            company_name=F("company__name"),
            company_logo=F("company__logo"),
            job_title=F("job_profile__title"),
            loc_string=F("location__loc_string")
        )
        .values(
            "id",
            "company_id",
            "company_name",
            "company_logo",
            "job_title",
            "job_profile_id",
            "job_type",
            "location_id",
            "loc_string",
            "application_link",
            "status",
            "weight",
            "updated_at",
            "created_at"
        )
    )

    actions = []

    for job in qs:
        # Process company logo URL
        if job.get('company_logo'):
            job['company_logo'] = get_image_url(job['company_logo'])
        
        # Add job_type_display based on job_type choice
        job_type = job.get('job_type')
        if job_type and job_type in JOB_TYPE_MAP: # type: ignore
            job['job_type_display'] = JOB_TYPE_MAP.get(job_type, "")
        else:
            job['job_type_display'] = ""
        
        actions.append({
            "_index": INDEX_NAME,
            "_id": job["id"],
            "_source": job
        })

    if actions:
        helpers.bulk(es, actions)
        print(f"Synced {len(actions)} jobs to Elasticsearch!")
    else:
        print("No jobs to sync.")

    return len(actions)


def delete_job_from_es(job_id):
    """Delete a specific job from Elasticsearch."""
    try:
        es.delete(index=INDEX_NAME, id=job_id)
        print(f"Deleted job {job_id} from Elasticsearch")
    except Exception as e:
        print(f"Error deleting job {job_id}: {e}")


def sync_single_job_to_es(job_id):
    """
    Sync a single job to Elasticsearch.
    
    Args:
        job_id: ID of the job to sync
        
    Returns:
        Boolean indicating success
    """
    try:
        job = DEBJobOpening.objects.get(id=job_id)
        
        # Only sync published jobs with application link
        if job.status != 1 or not job.application_link:
            # Delete from ES if unpublished
            try:
                es.delete(index=INDEX_NAME, id=job_id)
                print(f"Deleted unpublished job {job_id} from Elasticsearch")
            except:
                pass
            return False
        
        # Get related fields
        job_data = {
            "id": job.id,
            "company_id": job.company_id,
            "job_profile_id": job.job_profile_id,
            "job_type": job.job_type,
            "location_id": job.location_id,
            "application_link": job.application_link,
            "status": job.status,
            "weight": job.weight,
            "updated_at": job.updated_at.isoformat() if job.updated_at else None,
            "created_at": job.created_at.isoformat() if job.created_at else None,
        }
        
        # Get company name and logo
        if job.company:
            job_data["company_name"] = job.company.name
            if job.company.logo:
                job_data["company_logo"] = get_image_url(job.company.logo)
        
        # Get job title
        if job.job_profile:
            job_data["job_title"] = job.job_profile.title
        
        # Get location string
        if job.location:
            job_data["loc_string"] = job.location.loc_string
        
        # Add job_type_display
        job_type = job_data.get("job_type")
        if job_type and job_type in JOB_TYPE_MAP:
            job_data["job_type_display"] = JOB_TYPE_MAP.get(job_type, "")
        else:
            job_data["job_type_display"] = ""
        
        # Index to Elasticsearch
        es.index(index=INDEX_NAME, id=job.id, document=job_data)
        print(f"Synced job {job_id} to Elasticsearch")
        return True
        
    except DEBJobOpening.DoesNotExist:
        print(f"Job {job_id} not found in database")
        try:
            es.delete(index=INDEX_NAME, id=job_id)
        except:
            pass
        return False
    except Exception as e:
        print(f"Error syncing job {job_id}: {e}")
        return False


if __name__ == "__main__":
    sync_jobs_to_es()
