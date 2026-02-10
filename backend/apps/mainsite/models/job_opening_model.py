from django.db import models
# from django.utils import timezone
# from froala_editor.fields import FroalaField
# from versatileimagefield.fields import VersatileImageField


class Jobs(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=255, null=True, blank=True)
    salary_average = models.IntegerField(blank=True, null=True)
    salary_starting = models.IntegerField(blank=True, null=True)
    salary_junior_level = models.IntegerField(blank=True, null=True)
    salary_middle_level = models.IntegerField(blank=True, null=True)
    salary_senior_level = models.IntegerField(blank=True, null=True)
    salary_top_level = models.IntegerField(blank=True, null=True)
    status = models.IntegerField(blank=True, null=True, default=0)
    created = models.DateTimeField(blank=False, null=False)
    updated = models.DateTimeField(blank=False, null=False)
    created_by = models.IntegerField(blank=False, null=False)
    updated_by = models.IntegerField(blank=False, null=False)

    class Meta:
        db_table = 'jobs_master'
        managed = True
        verbose_name = 'jobs_master'
        verbose_name_plural = 'jobs_master'

class Company(models.Model):
    name = models.CharField(max_length=255, unique=True)
    popular_name = models.CharField(max_length=255, null=True, blank=True, unique=True)
    logo = models.CharField(max_length=255, null=True, blank=True)
    published = models.CharField(max_length=255)
    remark = models.CharField(max_length=255, null=True, blank=True)
    created = models.DateTimeField()
    created_by = models.IntegerField(null=False, blank=False)
    updated = models.DateTimeField()
    updated_by = models.IntegerField(null=False, blank=False)

    class Meta:
        verbose_name = 'company'
        verbose_name_plural = 'companies'
        db_table = 'companies'
        ordering = ['created']
        indexes = [
            models.Index(fields=['name', ]),
            models.Index(fields=['popular_name', ]),
            models.Index(fields=['published', ]),
        ]
    
    def __str__(self):
        return self.name



class CareerWorkAttributeMaster(models.Model):

    UNPUBLISHED, PUBLISHED = range(2)
    STATUSES = [
        (UNPUBLISHED, 'Unpublished'),
        (PUBLISHED, 'Published'),
    ]

    # TODO: Define fields here
    name = models.CharField(max_length=255)
    created = models.DateTimeField(blank=False, null=False)
    updated = models.DateTimeField(blank=False, null=False)
    created_by = models.IntegerField(blank=True, null=True)
    updated_by = models.IntegerField(blank=True, null=True)
    status = models.IntegerField(choices=STATUSES, default=UNPUBLISHED)

    class Meta:
        db_table = 'career_work_attribute_master'
        managed = False
        verbose_name = 'CareerWorkAttributeMaster'
        verbose_name_plural = 'CareerWorkAttributeMaster'


class Countries(models.Model):
    name = models.CharField(max_length=255)
    iso_code = models.CharField(max_length=255, null=True, blank=True)
    synonyms = models.CharField(max_length=255, null=True, blank=True)
    created = models.DateTimeField(blank=True)
    created_by = models.IntegerField(null=True, blank=True)
    updated = models.DateTimeField(blank=True)
    updated_by = models.IntegerField(null=True, blank=True)
    status = models.CharField(max_length=255, null=True, blank=True)
    weight = models.IntegerField(null=True, blank=True)
    idp_country_image = models.CharField(max_length=255, null=True, blank=True)
    country_code = models.IntegerField(null=True,blank=True)

    class Meta:
        managed = False
        db_table = 'countries'
    
    def __str__(self):
        return self.name

class States(models.Model):
    name = models.CharField(max_length=255)
    country_id = models.IntegerField(null=True, blank=True)
    iso_code = models.CharField(max_length=255, null=True, blank=True)
    synonyms = models.CharField(max_length=255, null=True, blank=True)
    is_group = models.CharField(max_length=255, null=True, blank=True)
    is_ut = models.CharField(max_length=255, null=True, blank=True)
    created = models.DateTimeField(blank=True)
    created_by = models.IntegerField(null=True, blank=True)
    updated = models.DateTimeField(blank=True)
    updated_by = models.IntegerField(null=True, blank=True)
    status = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'states'

    def __str__(self):
        return self.name

class Cities(models.Model):
    name = models.CharField(max_length=255)
    synonyms = models.CharField(max_length=255, null=True, blank=True)
    is_district = models.BooleanField(default=False)
    is_virtual = models.BooleanField(default=False)
    created = models.DateTimeField(blank=True)
    created_by = models.IntegerField(null=True, blank=True)
    updated = models.DateTimeField(blank=True)
    updated_by = models.IntegerField(null=True, blank=True)
    status = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        db_table = 'cities'
        managed = False
    
    def __str__(self):
        return self.name
    
class Location(models.Model):
    city = models.ForeignKey("Cities", db_constraint=False, on_delete=models.DO_NOTHING)
    state = models.ForeignKey("States", db_constraint=False, on_delete=models.DO_NOTHING)
    country = models.ForeignKey("Countries", db_constraint=False, on_delete=models.DO_NOTHING)
    place_id = models.CharField(max_length=255, null=True, blank=True)
    loc_string = models.CharField(max_length=255, null=True, blank=True)
    city_is_district = models.IntegerField(null=True, blank=True)
    virtual_loc = models.IntegerField(null=True, blank=True)
    lat = models.FloatField(max_length=255, null=True, blank=True)
    lng = models.FloatField(max_length=255, null=True, blank=True)
    from_google = models.BooleanField(null=False, blank=True)
    created = models.DateTimeField(blank=True)
    created_by = models.IntegerField(null=True, blank=True)
    updated = models.DateTimeField(blank=True)
    updated_by = models.IntegerField(null=True, blank=True)
    status = models.CharField(max_length=255, null=True, blank=True)
    sa_status = models.IntegerField(default=0,null=True, blank=True)
    default_state = models.IntegerField(default=0,null=True, blank=True)
    is_top = models.IntegerField(default=0,null=True, blank=True)

    class Meta:
        db_table = 'location'
        managed = False

    def __str__(self):
        return f'{self.country.name} - {self.state.name} - {self.city.name}'

class DEBJobOpening(models.Model):

    FULL_TIME = 1
    PART_TIME = 2
    CONTRACT = 3
    REMOTE = 4

    JOB_TYPE_CHOICES = [
        (FULL_TIME, "Full Time"),
        (PART_TIME, "Part Time"),
        (CONTRACT, "Contract"),
        (REMOTE, "Remote"),
    ]

    JOB_STATUS_UNPUBLISHED = 0
    JOB_STATUS_PUBLISHED = 1
    JOB_STATUS_DELETED = 2

    STATUS_CHOICES = [
        (JOB_STATUS_UNPUBLISHED, "Unpublished"),
        (JOB_STATUS_PUBLISHED, "Published"),
        (JOB_STATUS_DELETED, "Deleted"),
    ]

    company = models.ForeignKey(Company, null=True, blank=True, on_delete=models.SET_NULL)
    job_profile = models.ForeignKey(Jobs, null=True, blank=True, on_delete=models.SET_NULL)
    designation = models.ForeignKey(CareerWorkAttributeMaster, null=True, blank=True, on_delete=models.SET_NULL)
    location = models.ForeignKey(Location, null=True, blank=True, on_delete=models.SET_NULL)     
    job_type = models.IntegerField(choices=JOB_TYPE_CHOICES, null=True,blank=True)
    post_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    application_link = models.URLField(max_length=500, null=True, blank=True)
    weight = models.IntegerField(blank=True, null=True)

    # Status
    status = models.IntegerField(choices = STATUS_CHOICES, default = JOB_STATUS_UNPUBLISHED)

    # Audit
    created_by = models.IntegerField(default=1)
    updated_by = models.IntegerField(default=1)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "deb_job_opening"

class CUSPopularCities(models.Model):
	city = models.ForeignKey(Cities, on_delete=models.CASCADE)
	name = models.CharField(max_length=45, null=False, blank=False)
	state = models.ForeignKey(States, on_delete=models.CASCADE)
	location = models.ForeignKey(Location, on_delete=models.CASCADE)
	status = models.IntegerField()
	weight = models.IntegerField(null=False, blank=False)
	added_on = models.DateTimeField(auto_now_add=True)
	updated_on = models.DateTimeField(auto_now=True)

	class Meta:
		managed = False
		db_table = "cnext_popular_cities"
		verbose_name = "cnext_popular_cities"
		verbose_name_plural = "cnext_popular_cities"




