import os
from google.ads.googleads.client import GoogleAdsClient
from google.ads.googleads.errors import GoogleAdsException

class AdsClient:
    """
    A wrapper around the Google Ads Python Client.
    Handles authentication and client initialization via YAML file or environment variables.
    """

    def __init__(self, config_path=None, version="v17"):
        """
        Initialize the Google Ads Client.

        Args:
            config_path (str, optional): Path to google-ads.yaml. 
                                         If None, looks for 'google-ads.yaml' in CWD or home dir,
                                         or falls back to env vars.
            version (str): API version to use (e.g., "v17").
        """
        try:
            if config_path:
                self.client = GoogleAdsClient.load_from_storage(config_path, version=version)
            elif os.path.exists("google-ads.yaml"):
                 self.client = GoogleAdsClient.load_from_storage("google-ads.yaml", version=version)
            else:
                # Tries to load from environment variables if no file is found
                # Requires GOOGLE_ADS_CONFIGURATION_FILE_PATH or specific env vars
                self.client = GoogleAdsClient.load_from_env(version=version)
            
            print(f"Successfully initialized Google Ads Client (v{version})")
            
        except GoogleAdsException as ex:
            print(f"Request with ID '{ex.request_id}' failed with status "
                  f"'{ex.error.code().name}' and includes the following errors:")
            for error in ex.failure.errors:
                print(f"\tError with message '{error.message}'.")
                if error.location:
                    for field_path_element in error.location.field_path_elements:
                        print(f"\t\tOn field: {field_path_element.field_name}")
            raise

    def get_service(self, service_name):
        """Helper to get a service client."""
        return self.client.get_service(service_name)

    def get_customer_id(self):
        """
        Helper to get the login customer ID if configured, 
        though usually operations require a specific client customer_id.
        """
        return self.client.login_customer_id

