import requests
import re
import urllib.parse
import logging


def get_download_link_from_mail_cloud_url(link):
    """
    Extracts and constructs the direct download URL from a Mail Cloud page.

    This function sends an HTTP GET request to the provided Mail Cloud URL, parses the response
    to extract necessary tokens and file names using regular expressions, and assembles the
    complete direct download link.

    :param link (str): The URL of the Mail Cloud page to extract the direct download link from.

    :return str or None: The constructed direct download URL if extraction is successful; otherwise, None.
    """
    try:
        logging.debug(f"<get_download_link_from_mail_cloud_url> Sending GET request to URL: {link}")
        response = requests.get(link)
        response.raise_for_status()  
        logging.debug("<get_download_link_from_mail_cloud_url> Successfully fetched the page content.")

        page_content = response.text

        stock_url_pattern = r'dispatcher.*?stock.*?url":"(.*?)"'
        stock_url_match = re.search(stock_url_pattern, page_content)
        if not stock_url_match:
            logging.error("<get_download_link_from_mail_cloud_url> Failed to find the base stock URL in the page content.")
            return None
        stock_url = stock_url_match.group(1)
        logging.debug(f"<get_download_link_from_mail_cloud_url> Base stock URL extracted: {stock_url}")

        dwl_token_pattern = r'dwl_token":"(.*?)"'
        dwl_token_match = re.search(dwl_token_pattern, page_content)
        if not dwl_token_match:
            logging.error("<get_download_link_from_mail_cloud_url> Failed to find the download token (dwl_token) in the page content.")
            return None
        dwl_token = dwl_token_match.group(1)
        logging.debug(f"<get_download_link_from_mail_cloud_url> Download token (dwl_token) extracted: {dwl_token}")

        name_pattern = r'name":"(.*?)"'
        name_match = re.search(name_pattern, page_content)
        if not name_match:
            logging.debug("<get_download_link_from_mail_cloud_url> Failed to find the file name in the page content.")
            return None
        name = name_match.group(1)
        logging.debug(f"<get_download_link_from_mail_cloud_url> File name extracted: {name}")

        encoded_name = urllib.parse.quote(name)
        logging.debug(f"<get_download_link_from_mail_cloud_url> Encoded file name for URL: {encoded_name}")

        full_url = f"{stock_url}get/{dwl_token}/{encoded_name}"
        logging.info(f"<get_download_link_from_mail_cloud_url> Constructed direct download URL: {full_url}")

        return full_url

    except requests.RequestException as e:
        logging.error(f"<get_download_link_from_mail_cloud_url> HTTP request failed: {e}")
        return None
    except Exception as e:
        logging.error(f"<get_download_link_from_mail_cloud_url> An unexpected error occurred: {e}")
        return None



