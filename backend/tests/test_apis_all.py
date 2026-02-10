from django.test import TestCase, Client
from django.urls import reverse

class AllAPIsTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.version = 1

    def test_deb_news_listing(self):
        # api/<int:version>/deb/news-listing
        url = f"/api/{self.version}/deb/news-listing"
        response = self.client.get(url)
        print(f"Testing {url}: Status {response.status_code}")
        # Expecting at least not 404. 
        # Depending on auth or required params, might be 200, 400, 401, or 403.
        self.assertNotEqual(response.status_code, 404, f"Endpoint {url} not found")

    def test_deb_navbar_listing(self):
        # api/<int:version>/deb/navbar-listing
        url = f"/api/{self.version}/deb/navbar-listing"
        response = self.client.get(url)
        print(f"Testing {url}: Status {response.status_code}")
        self.assertNotEqual(response.status_code, 404, f"Endpoint {url} not found")

    def test_deb_news_detail(self):
        # api/<int:version>/deb/news-detail-page
        url = f"/api/{self.version}/deb/news-detail-page"
        # This probably needs an ID or slug parameter, so 400 is likely if missing
        response = self.client.get(url) 
        print(f"Testing {url}: Status {response.status_code}")
        self.assertNotEqual(response.status_code, 404, f"Endpoint {url} not found")

    def test_deb_home_page(self):
        # api/<int:version>/deb/home-page
        url = f"/api/{self.version}/deb/home-page"
        response = self.client.get(url)
        print(f"Testing {url}: Status {response.status_code}")
        self.assertNotEqual(response.status_code, 404, f"Endpoint {url} not found")

    def test_signup_otp(self):
        # api/<int:version>/send-otp-signup
        url = f"/api/{self.version}/send-otp-signup"
        response = self.client.post(url, {}) # POST request usually
        print(f"Testing {url}: Status {response.status_code}")
        self.assertNotEqual(response.status_code, 404, f"Endpoint {url} not found")

    def test_login_otp(self):
        # api/<int:version>/send-otp-login
        url = f"/api/{self.version}/send-otp-login"
        response = self.client.post(url, {})
        print(f"Testing {url}: Status {response.status_code}")
        self.assertNotEqual(response.status_code, 404, f"Endpoint {url} not found")

    def test_google_signup(self):
        # api/<int:version>/google-signup
        url = f"/api/{self.version}/google-signup"
        response = self.client.post(url, {})
        print(f"Testing {url}: Status {response.status_code}")
        self.assertNotEqual(response.status_code, 404, f"Endpoint {url} not found")

    def test_google_login(self):
        # api/<int:version>/google-login
        url = f"/api/{self.version}/google-login"
        response = self.client.post(url, {})
        print(f"Testing {url}: Status {response.status_code}")
        self.assertNotEqual(response.status_code, 404, f"Endpoint {url} not found")

    def test_email_login(self):
        # api/<int:version>/email-login
        url = f"/api/{self.version}/email-login"
        response = self.client.post(url, {})
        print(f"Testing {url}: Status {response.status_code}")
        self.assertNotEqual(response.status_code, 404, f"Endpoint {url} not found")

    def test_email_signup(self):
        # api/<int:version>/email-signup
        url = f"/api/{self.version}/email-signup"
        response = self.client.post(url, {})
        print(f"Testing {url}: Status {response.status_code}")
        self.assertNotEqual(response.status_code, 404, f"Endpoint {url} not found")

    def test_account_status(self):
        # api/<int:version>/account/status
        url = f"/api/{self.version}/account/status"
        response = self.client.get(url)
        print(f"Testing {url}: Status {response.status_code}")
        self.assertNotEqual(response.status_code, 404, f"Endpoint {url} not found")

    def test_refresh_token(self):
        # api/<int:version>/gettoken/refreshtoken
        url = f"/api/{self.version}/gettoken/refreshtoken"
        response = self.client.post(url, {})
        print(f"Testing {url}: Status {response.status_code}")
        self.assertNotEqual(response.status_code, 404, f"Endpoint {url} not found")
