import os
import subprocess
import logging

from typing import Union

def convert_xls_to_xlsx(input_path: str) -> Union[str, None]:
    """
    Converts a .xls file to .xlsx using LibreOffice.
    
    The converted .xlsx file is saved in the same directory as the original .xls file.
    The original .xls file is deleted after successful conversion.
    
    :param input_path (str): The path to the .xls file.
    :return: str with path to the converted .xlsx file or None if conversion failed.
    """
    try:
        if not input_path.lower().endswith('.xls'):
            raise ValueError("The input file must have a .xls extension.")
        
        outdir = os.path.dirname(input_path)
        base_name = os.path.splitext(os.path.basename(input_path))[0] + '.xlsx'
        output_path = os.path.join(outdir, base_name)
        
        subprocess.run([
            'libreoffice',
            '--headless',
            '--convert-to', 'xlsx',
            '--outdir', outdir,
            input_path
        ], check=True)
        
        if not os.path.exists(output_path):
            raise FileNotFoundError(f"The converted file was not found: {output_path}")
        
        os.remove(input_path)
        logging.debug(f"<convert_xls_to_xlsx> Conversion completed and original file deleted: {output_path}")
        
        return output_path
    except subprocess.CalledProcessError as e:
        logging.error(f"<convert_xls_to_xlsx> Error during conversion process: {e}")
        raise
    except Exception as e:
        logging.error(f"<convert_xls_to_xlsx> An error has occurred: {e}")
        raise