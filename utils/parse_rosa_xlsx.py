import logging
import datetime
import xlrd
import re
import os

from .check_dir import check_client_dir


def try_parse_int(num):
    """Сhecks the incoming object and returns the int value.
    
    :param num: an incoming object.
    :return: int value or zero if the check failed. 
    """
    if isinstance(num, str):
        dig_list = [int(s) for s in re.findall(r'\b\d+\b', num)]
        if len(dig_list) > 0:
            return dig_list[0]
        else:
            return 0
    elif isinstance(num, int):
        return num
    else:
        return 0

def try_parse_float(num):
    """Сhecks the incoming object and returns the float value.
    
    :param num: an incoming object.
    :return: int value or zero if the check failed. 
    """
    if isinstance(num, str):
        dig_list = [float(s) for s in re.findall(r'\b\d+\b', num)]
        if len(dig_list) > 0:
            return dig_list[0]
        else:
            return 0
    elif isinstance(num, float):
        return num
    else:
        return 0

def parse_rosa_xlsx(input_file_path:str):
    """Reads the saved xlsx file and generates product cards. In case of success
    saves the product cards in cards_id.pkl, deletes the xlsx input file and returns
    a list with product cards.
    
    :param input_file_path: a path to the xlsx file.
    :return: a list with product cards or zero if error occured. 
    """

    if os.path.exists(input_file_path) and os.path.isfile(input_file_path):
        logging.debug("<parse_rosa_xlsx> Loading xlsx file from " + input_file_path)
    else:
        raise Exception(f'\n<parse_rosa_xlsx> File {input_file_path} not exists, stop parsing')

    card_list = []

    rb = xlrd.open_workbook(input_file_path,formatting_info=True)
    
    sheet = rb.sheet_by_index(0)
    brand = 0

    for rownum in range(sheet.nrows):
        row = sheet.row_values(rownum)
        if len(row) == 12 and row[2] == '' and row[1] != '':
            if not re.search(r'\bR\d\d\b', row[1]):
                if 'чтобы' in row[1].lower() or 'цены' in row[1].lower():
                    continue
                brand = row[1]
            else:
                continue
        if len(row) == 12 and row[1] != ''\
            and row[2] != ''\
            and row[3] != ''\
            and row[4] != ''\
            and row[5] != ''\
            and row[6] != ''\
            and row[7] != ''\
            and row[8] != ''\
            and row[9] != ''\
            and row[10] != ''\
            and row[11] != '':
            card = {}
            card['balance'] = try_parse_float(row[11])
            if card['balance'] < 1:
                continue
            card['id'] = f"520{row[1]}"
            card['brand'] = brand
            card['model'] = row[2]
            card['diameter'] = row[3].replace('R', '')
            card['width'] = try_parse_int(row[4])
            pcd = row[5]
            if len(pcd.split('/')) == 2:
                item_list = pcd.split('/')
                if '*' in item_list[0] and not '*' in item_list[1]:
                    pcd_arr = item_list[0].split('*')
                    if len(pcd_arr) == 2:
                        card['bolts_count'] = pcd_arr[0]
                        card['bolts_spacing'] = pcd_arr[1]
                        card['bolts_count_2'] = pcd_arr[0]
                        card['bolts_spacing_2'] = item_list[1]
                    else:
                        continue
                elif '*' in item_list[0] and '*' in item_list[1]:
                    for item in item_list:
                        pcd_arr = item.split('*')
                        if len(pcd_arr) == 2:
                            if 'bolts_count' in card:
                                card['bolts_count_2'] = pcd_arr[0]
                            else:
                                card['bolts_count'] = pcd_arr[0]
                            if 'bolts_spacing' in card:
                                card['bolts_spacing_2'] = pcd_arr[1]
                            else:
                                card['bolts_spacing'] = pcd_arr[1]
                        else:
                            continue
                elif not '*' in item_list[0] and '*' in item_list[1]:
                    pcd_arr = item_list[1].split('*')
                    if len(pcd_arr) == 2:
                        card['bolts_count'] = pcd_arr[0]
                        card['bolts_spacing'] = pcd_arr[1]
                        card['bolts_count_2'] = item_list[0]
                        card['bolts_spacing_2'] = pcd_arr[1]                        
                    else:
                        continue
            else:
                pcd_arr = pcd.split('*')
                if len(pcd_arr) == 2:
                    card['bolts_count'] = pcd_arr[0]
                    card['bolts_spacing'] = pcd_arr[1]
                else: 
                    continue
            card['et'] = row[6]
            card['dia'] = row[7]
            card['color'] = row[9]
            card['price'] = try_parse_float(row[10])/4
            card_list.append(card)

    if len(card_list) > 0:
        logging.info(f"<parse_rosa_xlsx> succes, rosa cards: {len(card_list)}")
        return card_list
    else:
        logging.error(f"<parse_rosa_xlsx> cards_list is empty")
        return 0
