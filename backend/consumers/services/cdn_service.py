import json, os

import requests, time

from django.conf import settings
from backend.consumers.services.logging_service import logger
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor



class CDNService:

	def purge_urls(self, url=None, language_id=44):

		# return False

		# Import the EdgeGridAuth class for Akamai authentication
		from akamai.edgegrid import EdgeGridAuth

		# Fetch Akamai credentials from environment variables
		client_secret = os.getenv('AKAMAI_CLIENT_SECRET')  # The client secret for the Akamai API
		host = os.getenv('AKAMAI_HOST')  # The host domain for Akamai API requests
		access_token = os.getenv('AKAMAI_ACCESS_TOKEN')  # The access token for Akamai authentication
		client_token = os.getenv('AKAMAI_CLIENT_TOKEN')  # The client token for Akamai authentication

		# Initialize EdgeGridAuth with the credentials
		auth = EdgeGridAuth(
			client_token=client_token,  # The client token
			client_secret=client_secret,  # The client secret
			access_token=access_token  # The access token
		)

		# Construct the full URL for the purge request endpoint
		purge_url = f"https://{host}/ccu/v3/invalidate/url"  # The endpoint for invalidating URLs on Akamai

		# Initialize an empty list to store the full URLs to be purged
		url_list = []

		# Loop through each URL provided in the 'url' argument
		for partial_url in url:
			full_url = partial_url  # Initialize the full_url variable with the current URL
			# If the base URL is not in the full URL, append the base URL to form a complete URL
			if settings.NEWS_BASE_URL not in full_url and (language_id == 44 or language_id == '44'):
				full_url = urljoin(settings.NEWS_BASE_URL, partial_url)  # Join the base URL with the relative URL
			elif settings.HINDI_NEWS_BASE_URL not in full_url and (language_id == 66 or language_id == '66'):
				full_url = urljoin(settings.HINDI_NEWS_BASE_URL, partial_url)  # Join the base URL with the relative URL

			# Ensure that the full URL is not already in the list (to avoid duplicates)
			if full_url not in url_list:
				url_list.append(full_url)  # Add the URL to the list if it's unique

		print("url_list", url_list)
		# Create the payload containing the list of URLs to be purged
		payload = {
			'objects': url_list  # 'objects' is the key required by the Akamai API for the URLs to purge
		}

		# Send the POST request to Akamai's purge endpoint with the payload and authentication


		# Send the POST request to Akamai's purge endpoint with the payload and authentication
		response = requests.post(purge_url, json=payload, auth=auth)

		try :
			self.warm_cache(url_list)
		except:
			None

		# The response will indicate whether the purge was successful or if there was an error

		"""
		This is not being used anymore, we have migrated to Akamai now

		headers = {
			"Content-Type": "application/json",
			"x-api-key": settings.WEB_API_KEY,
		}

		data = {
			"entity_type": "news_domain",
			"article_type": "",
			"path_list": url,
			"distribution_id": self.distribution_id,
		}
		url = f"{settings.CDN_API_URL}/api/1/invalidate-cdn-cache"
		response = requests.post(url, headers=headers, data=json.dumps(data))
		logger.log(
			source="CDN Purge class",
			request=f"response of cdn purge {response}",
		)
		"""

		logger.log(
			source="Akamai Purge function",
			request=f"response of akamai purge {response}",
		)
		
	def warm_cache(self, url_list, max_workers=10):
		headers = {"User-Agent": "CacheWarmerBot/1.0"}

		def warm(url):
			try:
				s = time.time()
				r = requests.get(url, headers=headers, timeout=10)
				print(f"[{r.status_code}] {url} ({round(time.time()-s,2)}s)")
				print(r.headers.get("X-Cache"), r.headers.get("Age"))
			except Exception as e:
				print(f"[Error] {url} -> {e}")

		with ThreadPoolExecutor(max_workers=max_workers) as ex:
			ex.map(warm, url_list)



	def purge_url_from_varnish(self, url=None, is_prefix=False):
		"""
		This is not being used anymore, we were serving traffic through Varnish, and purging the pods using cluster endpoint
		
		from kubernetes import client, config
		from eks_token import get_token
		purge_path = url
		response_list = []
		cluster_name = os.getenv('CLUSTER_NAME')
		namespace = os.getenv('CLUSTER_NAMESPACE')
		label_selector = os.getenv('APP_LABEL_SELECTOR')
		api_server_url = os.getenv('CLUSTER_API_ENDPOINT')

		token_reponse = get_token(cluster_name)
		token = token_reponse.get('status').get('token')

		k8s_configuration = client.Configuration()
		k8s_configuration.host = api_server_url
		k8s_configuration.verify_ssl = False
		k8s_configuration.api_key = {"authorization": "Bearer " + token}
		client.Configuration.set_default(k8s_configuration)

		v1 = client.CoreV1Api()
		ret = v1.list_namespaced_pod(namespace=namespace, label_selector=label_selector)

		headers = {
			'Host': os.getenv('VARNISH_HOST')
		}

		for pod in ret.items:
			pod_ip = pod.status.pod_ip

			if pod_ip:
				if is_prefix:
					headers['X-Purge-Prefix'] = purge_path
				# else:
				# 	headers['X-Purge-URL'] = purge_path
	 
				purge_url = f'http://{pod_ip}/{purge_path}'
				response = requests.request('PURGE', purge_url, headers=headers)
				response_list.append(response.content)


		logger.log(
			source="Varnish Purge function",
			request=f"response of varnish purge {response_list}",
		)
		"""
		pass
