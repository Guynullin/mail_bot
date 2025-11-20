import logging

from pathlib import Path

from utils import check_mail, send_message, send_message_to_channel
from config import MAIL_PASS, USERNAME, IMAP_SERVER, LOG_PATH, LOGFILE,\
    SILENT

def main() -> None:
    """Сhecks the mail.

    :return: None.
    """
    Path(LOG_PATH).mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, filename=LOGFILE, filemode='a',\
                    format="%(asctime)s %(levelname)s %(message)s")

    logging.info(f'\n\nStart')
    try:

        check_mail(mail_pass=MAIL_PASS, username=USERNAME,\
                            imap_server=IMAP_SERVER)


    except Exception as ex:
        logging.error(ex)
        if not SILENT:
            send_message_to_channel(f"Ошибка: {ex}")
        send_message(f'Error: {ex}')

    logging.info(f'End')


if __name__ == '__main__':
    main()