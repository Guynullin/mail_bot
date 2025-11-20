import logging
import imaplib
import email
import os
import re
import datetime

from email.header import decode_header
from email.message import Message
from typing import Optional, List

from .tg_bot import send_message, send_message_to_channel
from .check_dir import check_client_dir
from .parse_dakar_xlsx import parse_dakar_xlsx
from .parse_rosa_xlsx import parse_rosa_xlsx
from .get_download_link_from_mail_cloud_url import get_download_link_from_mail_cloud_url
from .download_diskopt_file import download_diskopt_file
from .find_rate import find_rate
from .convert_xls_to_xlsx import convert_xls_to_xlsx
from .process_xlsx_diskopt import process_xlsx_diskopt
from xml_api import record_xml
from config import SILENT, PHOTO_PATH_DAKAR, PHOTO_URL_DAKAR, RATE_PATH, PHOTO_PATH_DISKOPT, PHOTO_URL_DISKOPT




def save_attachment(part: Message, directory: str) -> Optional[str]:
    """
    Saves an email attachment to the specified directory.

    :param part (Message): The email part containing the attachment.
    :param directory (str): The path to the directory where the attachment will be saved.

    :return Optional[str]: The path to the saved file, or None if saving failed.
    """
    filename = part.get_filename()
    if filename:
        decoded_header = decode_header(filename)[0]
        decoded_filename = decoded_header[0]
        if isinstance(decoded_filename, bytes):
            encoding = decoded_header[1] if decoded_header[1] else 'utf-8'
            try:
                filename = decoded_filename.decode(encoding)
            except Exception as e:
                logging.error(f"<save_attachment> Failed to decode filename: {e}")
                filename = decoded_filename.decode('utf-8', errors='ignore')
        else:
            filename = decoded_filename
        file_path = os.path.join(directory, filename)
        try:
            with open(file_path, 'wb') as f:
                f.write(part.get_payload(decode=True))
            logging.info(f"<save_attachment> File saved: {filename}")
            return file_path
        except Exception as e:
            logging.error(f"<save_attachment> Failed to save file {filename}: {e}")
    return None


def send_success(filename: str, description: str) -> None:
    """
    Sends a success message after successfully processing a file.

    :param filename (str): The name of the processed file.
    :param description (str): The description of the processing step.
    """
    if not SILENT:
        send_message_to_channel(f'Файл {filename} получен, {description} успешно создан.')
    send_message(f"The file {filename} was received successfully.")
    logging.info(f"<send_success> {description} successfully created for file {filename}.")


def send_error(description: str) -> None:
    """
    Sends an error message when processing fails.

    :param description (str): The description of the processing step that failed.
    """
    if not SILENT:
        send_message_to_channel(f'Возникла ошибка ({description}), xml файл не был создан.')
    send_message('An error occurred, the XML file was not created.')
    logging.error(f"<send_error> Error occurred while creating {description} XML file.")


def process_dakar_email(msg: Message, attachment_path: str) -> bool:
    """
    Processes emails from dakar-201910@mail.ru by extracting and handling specific attachments.

    :param msg (Message): The email message to process.
    :param attachment_path (str): The directory path where attachments should be saved.

    :return bool: True if processing was successful, False otherwise.
    """
    processed = False
    for part in msg.walk():
        if part.get_content_disposition() == 'attachment':
            filename = part.get_filename()
            if filename:
                try:
                    decoded_header = decode_header(filename)[0]
                    decoded_filename = decoded_header[0]
                    if isinstance(decoded_filename, bytes):
                        encoding = decoded_header[1] if decoded_header[1] else 'utf-8'
                        filename = decoded_filename.decode(encoding)
                    else:
                        filename = decoded_filename
                except Exception as e:
                    logging.error(f"<process_dakar_email> Failed to decode filename: {e}")
                    continue

                filename_lower = filename.lower()
                if 'лить' in filename_lower and '.xlsx' in filename_lower:
                    file_path = os.path.join(attachment_path, filename)
                    try:
                        with open(file_path, 'wb') as new_file:
                            new_file.write(part.get_payload(decode=True))
                        logging.info(f"<process_dakar_email> File downloaded: {filename}")
                    except Exception as e:
                        logging.error(f"<process_dakar_email> Failed to save file {filename}: {e}")
                        continue

                    cards = parse_dakar_xlsx(
                        input_file_path=file_path,
                        photo_path=PHOTO_PATH_DAKAR,
                        photo_url=PHOTO_URL_DAKAR
                    )
                    if isinstance(cards, list) and cards:
                        if record_xml(cards=cards, filename='dakar.xml') == 1:
                            send_success(filename, 'dakar')
                            processed = True
                        else:
                            send_error('dakar')
                    else:
                        send_error('dakar')
    return processed


def process_rosa_email(msg: Message, attachment_path: str) -> bool:
    """
    Processes emails from shop@ro-sa.ru by extracting and handling specific attachments.

    :param msg (Message): The email message to process.
    :param attachment_path (str): The directory path where attachments should be saved.

    :return bool: True if processing was successful, False otherwise.
    """
    processed = False
    for part in msg.walk():
        if part.get_content_disposition() == 'attachment':
            filename = part.get_filename()
            if filename and 'литые диски' in filename.lower() and filename.lower().endswith('.xls'):
                file_path = save_attachment(part, attachment_path)
                if file_path:
                    cards = parse_rosa_xlsx(input_file_path=file_path)
                    if isinstance(cards, list) and cards:
                        if record_xml(cards=cards, filename='rosa.xml') == 1:
                            send_success(os.path.basename(file_path), 'rosa')
                            processed = True
                        else:
                            send_error('rosa')
    return processed


def process_diskopt_email(msg: Message, attachment_path: str) -> bool:
    """
    Processes emails from abish-@mail.ru by extracting download links and handling files.

    :param msg (Message): The email message to process.
    :param attachment_path (str): The directory path where attachments should be saved.

    :return bool: True if processing was successful, False otherwise.
    """
    processed = False
    for part in msg.walk():
        if part.get_content_type() == 'text/plain':
            try:
                payload = part.get_payload(decode=True).decode(part.get_content_charset() or 'utf-8', errors='ignore')
            except Exception as e:
                logging.error(f"<process_diskopt_email> Failed to decode email part: {e}")
                continue

            if "К этому письму приложены ссылки на следующие файлы:" in payload:
                file_link_pattern = re.compile(
                    r'\d+\.\s*(Склад\s*Диски\.xls)\s*\([^\)]+\)\s*Ссылка для скачивания файлов:\s*(https?://\S+)',
                    re.IGNORECASE
                )
                matches = file_link_pattern.findall(payload)
                logging.debug(f"<process_diskopt_email> Found matches: {matches}")

                for filename, url in matches:
                    filename = filename.strip()
                    url = url.strip()
                    logging.debug(f"<process_diskopt_email> Found file: {filename} with link: {url}")

                    if "склад диски" in filename.lower() and filename.lower().endswith(('.xls', '.xlsx')):
                        download_link = get_download_link_from_mail_cloud_url(url)
                        if download_link:
                            downloaded_path = download_diskopt_file(download_link, attachment_path, filename)
                            if downloaded_path:
                                logging.info(f"<process_diskopt_email> File downloaded: {filename}")
                                if downloaded_path.lower().endswith('.xls'):
                                    try:
                                        downloaded_path = convert_xls_to_xlsx(downloaded_path)
                                        logging.info(f"<process_diskopt_email> File converted to .xlsx: {downloaded_path}")
                                    except Exception as e:
                                        logging.error(f"<process_diskopt_email> Failed to convert file {downloaded_path}: {e}")
                                        continue
                                rate = find_rate(RATE_PATH)
                                if rate:
                                    cards = process_xlsx_diskopt(
                                        xlsx_path=downloaded_path,
                                        image_path=PHOTO_PATH_DISKOPT,
                                        root_url=PHOTO_URL_DISKOPT,
                                        rate=rate
                                    )
                                    if isinstance(cards, list) and cards:
                                        for index, card in enumerate(cards):
                                            card.update({'id': index + 1})
                                        if record_xml(cards=cards, filename='diskopt.xml') == 1:
                                            send_success(filename, 'diskopt')
                                            processed = True
                                        else:
                                            send_error('diskopt')
                                else:
                                    send_message('<DISKOPT> Файл с текущим курсом не найден, создайте файл.')
                                    logging.error("<process_diskopt_email> Current rate file not found, please create the file.")
    return processed


def check_mail(mail_pass: str, username: str, imap_server: str) -> None:
    """
    Checks the email inbox for specific unread messages, processes attachments or links,
    and generates corresponding XML files based on the email content.

    :param mail_pass (str): The password for the email account.
    :param username (str): The username/email address of the email account.
    :param imap_server (str): The address of the IMAP server.

    :return None
    """
    # Connect to the IMAP server
    try:
        imap = imaplib.IMAP4_SSL(imap_server)
        imap.login(username, mail_pass)
        logging.info("<check_mail> Successfully connected to IMAP server.")
    except imaplib.IMAP4.error as e:
        logging.error(f"<check_mail> Failed to connect to IMAP server: {e}")
        return

    # Create directory for saving attachments
    date_str = datetime.datetime.today().strftime("%d-%m-%Y")
    base_path = check_client_dir('xls')
    attachment_path = os.path.join(base_path, date_str)
    try:
        os.makedirs(attachment_path, exist_ok=True)
        logging.info(f"<check_mail> Attachments will be saved to: {attachment_path}")
    except Exception as e:
        logging.error(f"<check_mail> Failed to create directory {attachment_path}: {e}")
        imap.logout()
        return

    imap.select("INBOX")

    # Search for unread messages
    status, response = imap.search(None, "UNSEEN")
    if status != "OK":
        logging.error("<check_mail> Failed to retrieve unread messages.")
        imap.logout()
        return

    unread_msg_nums = response[0].split()
    logging.info(f"<check_mail> Found {len(unread_msg_nums)} unread message(s).")

    # Flags to track processed emails
    flags = {
        'dakar': False,
        'rosa': False,
        'diskopt': False
    }

    # Process each unread message
    for num in unread_msg_nums:
        try:
            res, msg_data = imap.fetch(num, '(RFC822)')
            if res != "OK":
                logging.error(f"<check_mail> Failed to fetch message number {num}.")
                continue

            msg = email.message_from_bytes(msg_data[0][1])

            from_header = msg.get('From', '')
            from_address = email.utils.parseaddr(from_header)[1].lower()
            logging.info(f"<check_mail> Processing email from: {from_header} ({from_address})")

            if 'dakar-201910@mail.ru' in from_address:
                if process_dakar_email(msg, attachment_path):
                    flags['dakar'] = True

            elif 'shop@ro-sa.ru' in from_address:
                if process_rosa_email(msg, attachment_path):
                    flags['rosa'] = True

            elif 'abish-@mail.ru' in from_address:
                if process_diskopt_email(msg, attachment_path):
                    flags['diskopt'] = True

            else:
                logging.info(f"<check_mail> Email from unknown sender: {from_address}")

        except Exception as e:
            logging.error(f"<check_mail> Error processing message number {num}: {e}")

    # Check if any emails were processed
    if not any(flags.values()):
        if not SILENT:
            send_message_to_channel('Почта проверена, письма отсутствуют.')
        send_message('The mail has been checked, there are no relevant emails.')
        logging.info("<check_mail> No emails were processed.")

    # Close the IMAP connection
    try:
        imap.close()
        imap.logout()
        logging.info("<check_mail> IMAP connection closed.")
    except Exception as e:
        logging.error(f"<check_mail> Failed to close IMAP connection: {e}")