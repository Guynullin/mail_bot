import os
import logging
import requests
from typing import Optional


def download_diskopt_file(url: str, input_dir: str, filename: Optional[str] = None) -> Optional[str]:
    """
    Downloads a file from the given URL and saves it to the specified directory.

    :param url (str): The URL of the file to download.
    :param input_dir (str): The directory where the file will be saved.
    :param filename (Optional[str], optional): The name to save the file as. If not provided, it is extracted from the URL.

    :return Optional[str]: The path to the saved file, or None if the download failed.
    """
    try:
        response = requests.get(url, stream=True, timeout=60)
        response.raise_for_status()

        if not filename:
            # Extract filename from URL if not provided
            filename = os.path.basename(url.split("?")[0])

        # Create the directory if it does not exist
        os.makedirs(input_dir, exist_ok=True)
        file_path = os.path.join(input_dir, filename)

        with open(file_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        logging.debug(f"<download_diskopt_file> File downloaded and saved to: {file_path}")
        return file_path
    except Exception as e:
        logging.error(f"<download_diskopt_file> Failed to download file from URL {url}: {e}")
        return None