import os

from config import WEB_DIR, ROOT_DIR, CLIENT_DIR

def check_client_dir(dir_name:str):
    """Checks for the directory path, creates a directory if necessary.

    :param dir_name: the path to the directory.
    :return: a string with the path to the directory.
    """

    final_directory = os.path.join(CLIENT_DIR, dir_name)
    if not os.path.exists(final_directory):
        os.makedirs(final_directory)

    return final_directory

def check_dir(dir_name:str):
    """Checks for the directory path, creates a directory if necessary.

    :param dir_name: the path to the directory.
    :return: a string with the path to the directory.
    """
    final_directory = ROOT_DIR + dir_name
    if not os.path.exists(final_directory):
        os.makedirs(final_directory)

    return final_directory

def check_xml_dir(dir_name:str):
    """Checks for the directory path, creates a directory if necessary.

    :param dir_name: the path to the directory.
    :return: a string with the path to the directory.
    """
    final_directory = os.path.join(WEB_DIR, dir_name)
    if not os.path.exists(final_directory):
        os.makedirs(final_directory)

    return final_directory

