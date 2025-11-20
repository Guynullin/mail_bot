import os
import re
import logging

from typing import List, Dict, Any, Optional
from openpyxl import load_workbook
from openpyxl_image_loader import SheetImageLoader



def parse_column_b(s: str) -> Optional[Dict[str, Any]]:
    """
    Parse wheel specifications from a string format typically found in Excel Column B.
    
    The function expects strings in the following format:
    "17" 5*114.3 7.0 ET40 67.1 K-707 BKF/P"
    or
    "17" 5*114.3/60.1 7.0 ET40 67.1 K-707 BKF/P"
    
    :param s (str): Input string containing wheel specifications
        
    :return Optional[Dict[str, Any]]: Dictionary containing parsed wheel specifications
    or None if the string doesn't match the expected format.
    """
    s = s.replace('REPLICA ', '').replace('AFTERMARKET SSW ', '')
    s = s.replace(',', '.')
    
    pattern = re.compile(
        r'^(\d+)"\s+'                            
        r'(\d+)\*(\d+)(?:/(\d+(?:\.\d+)?))?\s+' 
        r'(\d+(?:\.\d+)?)\s+'                    
        r'ET(\d+)\s+'                            
        r'(\d+(?:\.\d+)?)\.*\s+'              
        r'([A-Z]+-\d+)(?:\(\w+\))?\s+'           
        r'(.+)$'                                 
    )
    
    match = pattern.match(s)
    if not match:
        return None
    
    diameter = match.group(1)
    bolts_count = match.group(2)
    bolts_spacing = match.group(3)
    bolts_spacing_2 = match.group(4)
    width = match.group(5)
    et = match.group(6)
    dia = match.group(7)
    model = match.group(8)
    color = match.group(9).strip()  
    
    wheel_data = {
        "diameter": diameter,
        "bolts_count": bolts_count,
        "bolts_spacing": bolts_spacing,
        "width": width,
        "et": et,
        "dia": f"{float(dia):.1f}",
        "model": model,
        "color": color
    }
    
    if bolts_spacing_2:
        wheel_data["bolts_spacing_2"] = bolts_spacing_2
    
    return wheel_data

def process_xlsx_diskopt(
    xlsx_path: str,
    image_path: str,
    root_url: str,
    rate: float
) -> List[Dict[str, Any]]:
    """
    Processes the Excel file and extracts necessary information based on specified conditions.

    :param xlsx_path: Path to the .xlsx file.
    :param image_path: Directory path to save images.
    :param root_url: Base URL for forming image links.
    :param rate: Current exchange rate for price conversion.
    :return: A list of dictionaries containing the extracted information.
    """
    logging.info(f"<process_xlsx_diskopt> Starting processing of Excel file: {xlsx_path}")
    
    os.makedirs(image_path, exist_ok=True)
    logging.debug(f"<process_xlsx_diskopt> Image directory verified at: {image_path}")
    
    try:
        wb = load_workbook(xlsx_path, data_only=True)
        logging.debug(f"<process_xlsx_diskopt> Workbook '{xlsx_path}' loaded successfully.")
    except Exception as e:
        logging.error(f"<process_xlsx_diskopt> Failed to load workbook '{xlsx_path}': {e}")
        return []
    
    ws = wb.worksheets[0]
    logging.debug(f"<process_xlsx_diskopt> Processing sheet: {ws.title}")
    image_loader = SheetImageLoader(ws)

    result = []
    
    for row in ws.iter_rows(min_row=1, values_only=False):
        row_number = row[0].row  
        logging.debug(f"<process_xlsx_diskopt> Processing row number: {row_number}")
        card = {}
        
        cell_a = row[0]
        cell_b = row[1]
        cell_c = row[2]
        cell_d = row[3]
        cell_e = row[4]
        
        if cell_b.value is None or not isinstance(cell_b.value, str):
            logging.debug(f"<process_xlsx_diskopt> Row {row_number} skipped: Column B is empty or not a string.")
            continue  
        parsed_b = parse_column_b(cell_b.value)
        if not parsed_b:
            logging.debug(f"<process_xlsx_diskopt> Row {row_number} skipped: Column B parsing failed.")
            continue
        # Update card with parsed data from column b
        card.update(parsed_b)
        logging.debug(f"<process_xlsx_diskopt> Row {row_number} card updated with parsed column B data.")

        # Column D: Rest
        if cell_d.value is None:
            logging.debug(f"<process_xlsx_diskopt> Row {row_number} skipped: Column D is empty.")
            continue
        try:
            rest = int(cell_d.value)
            if rest <= 0:
                logging.debug(f"<process_xlsx_diskopt> Row {row_number} skipped: Rest value {rest} is not greater than zero.")
                continue
            card["rest"] = rest
        except (ValueError, TypeError):
            logging.debug(f"<process_xlsx_diskopt> Row {row_number} skipped: Invalid rest value '{cell_d.value}'.")
            continue  
        
        # Column E: Price
        if cell_e.value is None:
            logging.debug(f"<process_xlsx_diskopt> Row {row_number} skipped: Column E is empty.")
            continue
        try:
            price_str = str(cell_e.value).replace(',', '.')
            price_float = float(price_str)
            price_converted = int(round(price_float * rate))
            card["price"] = price_converted
        except (ValueError, TypeError):
            logging.debug(f"<process_xlsx_diskopt> Row {row_number} skipped: Invalid price value '{cell_e.value}'.")
            continue  

        # Find the image in column A
        if image_loader.image_in(f'A{row_number}'):
            image = image_loader.get(f'A{row_number}')
        else:
            logging.debug(f"<process_xlsx_diskopt> Row {row_number} skipped: No image in column A.")
            continue
        # Save the image
        image_filename = f"{row_number}image.jpg"
        image_full_path = os.path.join(image_path, image_filename)
        try:
            image.save(image_full_path)
            logging.debug(f"<process_xlsx_diskopt> Image for row {row_number} saved at '{image_full_path}'.")
        except Exception as e:
            logging.error(f"<process_xlsx_diskopt> Failed to save image for row {row_number}: {e}")
            continue  
        # Form the image URL
        image_url = f"{root_url.rstrip('/')}/{image_filename}"
        card["img_big_my"] = image_url
        logging.debug(f"<process_xlsx_diskopt> Row {row_number} image URL set to '{image_url}'.")

        card["brand"] = f"Stuttgart-{card['model']}"
        card["rim_type"] = "Литой"

        # Form the "name" field
        name_parts = [
            "Stuttgart",
            card.get("model", ""),
            f"R{card.get('diameter', '')}",
            f"{card.get('width', '')}j",
            f"ET{card.get('et', '')}",
            f"{card.get('bolts_count', '')}*{card.get('bolts_spacing', '')}"
        ]
        
        if "bolts_spacing_2" in card:
            bolts_spacing_2 = card["bolts_spacing_2"].replace(',', '.')
            name_parts[-1] += f"/{bolts_spacing_2}"
        
        card["name"] = " ".join(name_parts).strip()
        logging.debug(f"<process_xlsx_diskopt> Row {row_number} name set to '{card['name']}'.")
        
        result.append(card)
        logging.debug(f"<process_xlsx_diskopt> Row {row_number} processed successfully.")
    
    logging.info(f"<process_xlsx_diskopt> Processing completed. Total valid rows: {len(result)}.")
    return result



