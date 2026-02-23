# TODO: Convert Job Listing to Elasticsearch

## Task: Convert job listing from database queries to Elasticsearch

### Steps:
1. [x] Update `es_sync.py` - Add proper index mapping and sync all required fields
2. [x] Implement `elastic_dao.py` - Add all query methods for Elasticsearch
3. [x] Update `controller.py` - Modify to use Elasticsearch instead of database queries
4. [x] Add Elasticsearch packages to requirements files
5. [x] Create `signals.py` - Add Django signals for automatic ES sync
6. [x] Update `apps.py` - Register signals in the ready() method

### Details:
- Elasticsearch index: `deb_jobs`
- All fields synced from DEBJobOpening model
- Implemented filtering, search, and pagination via Elasticsearch
- Django signals automatically sync jobs on create/update/delete

