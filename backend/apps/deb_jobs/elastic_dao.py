"""
Elasticsearch Data Access Object for DEB Jobs

This module provides Elasticsearch-based data access for job listings,
replacing database queries with Elasticsearch queries for better performance.
"""

from elasticsearch import Elasticsearch
from elasticsearch_dsl import Search, Q, A
from elasticsearch_dsl.query import MultiMatch, Term, Terms, Bool, Range, Match, Prefix

from backend.apps.deb_jobs.es_sync import INDEX_NAME

# Initialize Elasticsearch client
es = Elasticsearch("http://localhost:9200")

# Job type mapping (consistent with DEBJobOpening model)
JOB_TYPE_MAP = {
    1: "Full Time",
    2: "Part Time",
    3: "Contract",
    4: "Remote",
}


class ElasticDebJobsDao:
    """
    Elasticsearch Data Access Object for DEB Jobs
    """

    @staticmethod
    def get_all_jobs(company_id=None, role_id=None, search=None, job_types=None, location_id=None):
        """
        Get all jobs with optional filters.
        
        Args:
            company_id: Filter by company ID
            role_id: Filter by job profile/role ID
            search: Search query for company name or job title
            job_types: List of job types to filter
            location_id: Filter by location ID
            
        Returns:
            Tuple of (jobs list, location_filter)
        """
        # Build the query
        must_clauses = []
        filter_clauses = []

        # Always filter for published jobs with application link
        must_clauses.append({"term": {"status": 1}})
        must_clauses.append({"exists": {"field": "application_link"}})

        # Company filter
        if company_id:
            filter_clauses.append({"term": {"company_id": int(company_id)}})

        # Role filter (job_profile_id)
        if role_id:
            filter_clauses.append({"term": {"job_profile_id": int(role_id)}})

        # Location filter
        if location_id:
            filter_clauses.append({"term": {"location_id": int(location_id)}})
            # Also return location string for filter display
            location_filter = ElasticDebJobsDao._get_location_filter(location_id)
        else:
            location_filter = None

        # Job types filter
        if job_types:
            filter_clauses.append({"terms": {"job_type": job_types}})

        # Search query (company name or job title)
        if search and len(search) >= 3:
            must_clauses.append({
                "bool": {
                    "should": [
                        {"match": {"company_name": {"query": search, "boost": 2}}},
                        {"match": {"job_title": {"query": search, "boost": 2}}},
                    ],
                    "minimum_should_match": 1
                }
            })

        # Build the final query
        query = {
            "bool": {
                "must": must_clauses,
                "filter": filter_clauses
            }
        }

        # Execute search with sorting
        response = es.search(
            index=INDEX_NAME,
            body={
                "query": query,
                "sort": [
                    {"weight": {"order": "asc", "missing": "_last"}},
                    {"updated_at": {"order": "desc"}}
                ],
                "size": 1000  # Get all matching jobs for pagination in controller
            }
        )

        jobs = [hit["_source"] for hit in response["hits"]["hits"]]
        
        return jobs, location_filter

    @staticmethod
    def _get_location_filter(location_id):
        """Get location string for a given location ID."""
        try:
            response = es.get(index=INDEX_NAME, id=location_id, _source=["loc_string"])
            return response.get("_source", {}).get("loc_string")
        except:
            return None

    @staticmethod
    def get_scheduled_jobs(limit=10):
        """
        Get scheduled jobs for Home Page.
        
        Args:
            limit: Number of jobs to return
            
        Returns:
            List of jobs
        """
        query = {
            "bool": {
                "must": [
                    {"term": {"status": 1}},
                    {"exists": {"field": "application_link"}}
                ]
            }
        }

        response = es.search(
            index=INDEX_NAME,
            body={
                "query": query,
                "sort": [
                    {"weight": {"order": "asc", "missing": "_last"}},
                    {"updated_at": {"order": "desc"}}
                ],
                "size": limit
            }
        )

        return [hit["_source"] for hit in response["hits"]["hits"]]

    @staticmethod
    def get_search_suggestions(query: str):
        """
        Get search suggestions for companies and roles.
        
        Args:
            query: Search query string
            
        Returns:
            Dictionary with companies and roles lists
        """
        if len(query) < 3:
            return {"companies": [], "roles": []}

        # Search for companies
        company_query = {
            "bool": {
                "must": [
                    {"term": {"status": 1}},
                    {"exists": {"field": "application_link"}},
                    {"match": {"company_name": {"query": query, "boost": 2}}}
                ]
            }
        }

        company_response = es.search(
            index=INDEX_NAME,
            body={
                "query": company_query,
                "size": 5,
                "_source": ["company_id", "company_name"],
                "aggs": {
                    "unique_companies": {
                        "terms": {
                            "field": "company_id",
                            "size": 5
                        }
                    }
                }
            }
        )

        # Extract unique companies
        companies = []
        seen_company_ids = set()
        for hit in company_response["hits"]["hits"]:
            company = hit["_source"]
            if company.get("company_id") and company.get("company_name"):
                if company["company_id"] not in seen_company_ids:
                    companies.append({
                        "company_id": company["company_id"],
                        "company_name": company["company_name"],
                        "priority": 1 if company["company_name"].lower() == query.lower() else 2
                    })
                    seen_company_ids.add(company["company_id"])

        # Search for roles/job titles
        role_query = {
            "bool": {
                "must": [
                    {"term": {"status": 1}},
                    {"exists": {"field": "application_link"}},
                    {"match": {"job_title": {"query": query, "boost": 2}}}
                ]
            }
        }

        role_response = es.search(
            index=INDEX_NAME,
            body={
                "query": role_query,
                "size": 5,
                "_source": ["job_profile_id", "job_title"]
            }
        )

        # Extract unique roles
        roles = []
        seen_role_ids = set()
        for hit in role_response["hits"]["hits"]:
            role = hit["_source"]
            if role.get("job_profile_id") and role.get("job_title"):
                if role["job_profile_id"] not in seen_role_ids:
                    roles.append({
                        "job_profile_id": role["job_profile_id"],
                        "job_title": role["job_title"],
                        "priority": 1 if role["job_title"].lower() == query.lower() else 2
                    })
                    seen_role_ids.add(role["job_profile_id"])

        # Sort by priority
        companies.sort(key=lambda x: x["priority"])
        roles.sort(key=lambda x: x["priority"])

        return {
            "companies": companies[:5],
            "roles": roles[:5]
        }

    @staticmethod
    def get_job_filters():
        """
        Get available job type filters.
        
        Returns:
            List of job type filters with id and label
        """
        query = {
            "bool": {
                "must": [
                    {"term": {"status": 1}},
                    {"exists": {"field": "application_link"}}
                ],
                "must_not": [
                    {"term": {"application_link": ""}},
                    {"bool": {"must_not": {"exists": {"field": "job_type"}}}}
                ]
            }
        }

        response = es.search(
            index=INDEX_NAME,
            body={
                "query": query,
                "size": 0,
                "aggs": {
                    "job_types": {
                        "terms": {
                            "field": "job_type",
                            "size": 10
                        }
                    }
                }
            }
        )

        job_types = []
        for bucket in response.get("aggregations", {}).get("job_types", {}).get("buckets", []):
            job_type_id = bucket.get("key")
            if job_type_id and job_type_id in JOB_TYPE_MAP:
                job_types.append({
                    "id": job_type_id,
                    "label": JOB_TYPE_MAP[job_type_id]
                })

        # Sort by job type id
        job_types.sort(key=lambda x: x["id"])

        return job_types

    @staticmethod
    def has_jobs():
        """
        Check if any published jobs exist.
        
        Returns:
            Boolean indicating if jobs exist
        """
        query = {
            "bool": {
                "must": [
                    {"term": {"status": 1}},
                    {"exists": {"field": "application_link"}}
                ]
            }
        }

        response = es.count(index=INDEX_NAME, body={"query": query})
        return response["count"] > 0


class ElasticDebLocationDao:
    """
    Elasticsearch Data Access Object for Location Search
    """

    @staticmethod
    def get_popular_location_data():
        """
        Get popular locations with job counts.
        
        Returns:
            List of popular locations
        """
        query = {
            "bool": {
                "must": [
                    {"term": {"status": 1}},
                    {"exists": {"field": "application_link"}}
                ]
            }
        }

        response = es.search(
            index=INDEX_NAME,
            body={
                "query": query,
                "size": 0,
                "aggs": {
                    "locations": {
                        "terms": {
                            "field": "location_id",
                            "size": 3,
                            "order": {"_count": "desc"}
                        }
                    }
                }
            }
        )

        popular_locations = []
        for bucket in response.get("aggregations", {}).get("locations", {}).get("buckets", []):
            location_id = bucket.get("key")
            if location_id:
                # Get location details
                try:
                    location_doc = es.get(index=INDEX_NAME, id=location_id, _source=["loc_string"])
                    loc_string = location_doc.get("_source", {}).get("loc_string")
                    if loc_string:
                        popular_locations.append({
                            "location_id": location_id,
                            "location_string": loc_string,
                            "loc_count": bucket.get("doc_count", 0)
                        })
                except:
                    pass

        return popular_locations

    @staticmethod
    def get_searched_location_data(q=None):
        """
        Search locations by query string.
        
        Args:
            q: Search query string
            
        Returns:
            List of matching locations
        """
        if not q:
            return []

        query = {
            "bool": {
                "must": [
                    {"term": {"status": 1}},
                    {"exists": {"field": "application_link"}},
                    {"exists": {"field": "location_id"}},
                    {"match": {"loc_string": {"query": q}}}
                ]
            }
        }

        response = es.search(
            index=INDEX_NAME,
            body={
                "query": query,
                "size": 100,
                "_source": ["location_id", "loc_string"],
                "aggs": {
                    "unique_locations": {
                        "terms": {
                            "field": "location_id",
                            "size": 50
                        }
                    }
                }
            }
        )

        locations = []
        seen_location_ids = set()
        for hit in response["hits"]["hits"]:
            loc = hit["_source"]
            if loc.get("location_id") and loc.get("loc_string"):
                if loc["location_id"] not in seen_location_ids:
                    locations.append({
                        "location_id": loc["location_id"],
                        "location_string": loc["loc_string"]
                    })
                    seen_location_ids.add(loc["location_id"])

        return locations

