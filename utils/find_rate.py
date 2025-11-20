import os
import logging
import re
from typing import Optional

def find_rate(input_dir: str) -> Optional[float]:
    """
    Searches for .txt files in the given directory where the filename is a 2 or 3-digit number,
    possibly containing a comma as a decimal separator. Returns the largest number as a float.

    :param input_dir (str): Path to the directory to search.

    :return float: The largest number found in the filenames.
        Returns None if no matching files are found.
    """
    
    logging.debug(f"<find_rate> Starting to process directory: {input_dir}")

    if not os.path.isdir(input_dir):
        logging.error(f"<find_rate> The provided path is not a directory: {input_dir}")
        return None

    try:
        files = os.listdir(input_dir)
        logging.debug(f"<find_rate> Files found in directory: {files}")
    except Exception as e:
        logging.error(f"<find_rate> Error accessing directory {input_dir}: {e}")
        return None

    if not files:
        logging.info("<find_rate> No files found in the directory.")
        return None

    valid_numbers = []
    pattern = re.compile(r'^\d{2,3}(,\d)?$')

    for file in files:
        if file.endswith('.txt'):
            name_part = file[:-4]  
            logging.debug(f"<find_rate> Processing file: {file}, extracted name: {name_part}")

            if pattern.match(name_part):
                name_part_converted = name_part.replace(',', '.')
                logging.debug(f"<find_rate> Converted name for float: {name_part_converted}")

                try:
                    number = float(name_part_converted)
                    valid_numbers.append(number)
                    logging.debug(f"<find_rate> Valid number found: {number}")
                except ValueError:
                    logging.error(f"<find_rate> Filename could not be converted to float: {file}")
            else:
                logging.debug(f"<find_rate> Filename does not match the required pattern: {file}")

    if not valid_numbers:
        logging.error("<find_rate> No valid .txt files found with numeric filenames.")
        return None

    largest_number = max(valid_numbers)
    logging.info(f"<find_rate> The largest number found is: {largest_number}")

    return largest_number

