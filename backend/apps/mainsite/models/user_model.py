from django.db import models


class Users(models.Model):
    uid = models.IntegerField(primary_key=True)
    email = models.CharField(max_length=250)
    about = models.TextField(default=None)
    display_name = models.CharField(max_length=250)
    profile_picture = models.CharField(max_length=250)

    class Meta:
        db_table = "users"
        managed = False

    def __str__(self):
        return str(self.display_name)


class AuthorProfile(models.Model):

	CAREERS360 = 1
	NEWS=2
	Domain_CHOICES = (
		(CAREERS360,'Careers360'),
		(NEWS,'News'),
	)
	user = models.ForeignKey(Users, on_delete=models.DO_NOTHING, db_constraint=False)
	designation = models.CharField(max_length=255, default=None, null=True, blank=True)
	linkedin = models.CharField(max_length=255, default=None, null=True, blank=True)
	twitter = models.CharField(max_length=255, default=None, null=True, blank=True)
	instagram = models.CharField(max_length=255, default=None, null=True, blank=True)
	facebook = models.CharField(max_length=255, default=None, null=True, blank=True)
	experience = models.TextField(default=None, null=True, blank=True)
	education = models.TextField(default=None, null=True, blank=True)
	status = models.BooleanField(default=0, null=True, blank=True)
	profile_image = models.ImageField(upload_to='author-profile/',null=True, blank=True)
	added_on = models.DateTimeField(auto_now_add=True)
	updated_on = models.DateTimeField(auto_now=True)
	created_by = models.IntegerField(default=None, null=True, blank=True)
	updated_by = models.IntegerField(default=None, null=True, blank=True)
	author_type = models.CharField(max_length=255, default=None, null=True, blank=True)
	domain = models.IntegerField(choices=Domain_CHOICES)
	alias = models.CharField(max_length=255, default=None, null=True, blank=True)
	
	class Meta:
		db_table = 'author_profile'
		managed = False