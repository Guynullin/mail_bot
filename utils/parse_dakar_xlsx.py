import logging
import random
import datetime
import pickle
import re
import os

from openpyxl import load_workbook
from openpyxl_image_loader import SheetImageLoader
from .check_dir import check_client_dir


def try_parse(num):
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

def parse_models(cards: list):
    """Sets the correct model and brand names in the product cards.
    
    :param cards: a list with product cards.
    :return: a list with product cards or zero if error occured. 
    """
    counter = 0

    for card in cards:
        brand = card['desc']

        if re.search(r'\bvw[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле Volkswagen'
        elif re.search(r'\bty[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле Toyota'
        elif 'kalina' in brand.lower() or 'калина' in brand.lower()\
            or 'vesta' in brand.lower():
            card['brand'] = 'Lada'
        elif 'солярис' in brand.lower() or 'solaris' in brand.lower()\
            or re.search(r'\bhnd[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле Hyundai'
        elif re.search(r'\bci[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле Citroen'
        elif re.search(r'\bns[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле Nissan'
        elif re.search(r'\bopl[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле Opel'
        elif re.search(r'\bau[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле Audi'
        elif re.search(r'\bbm[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле BMW'
        elif re.search(r'\bfd[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле Ford'
        elif re.search(r'\bki[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле KIA'
        elif re.search(r'\blx[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле Lexus'
        elif re.search(r'\bmb[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле Mercedes'
        elif re.search(r'\bsk[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле Skoda'
        elif re.search(r'\bmz[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле Mazda'
        elif re.search(r'\blr[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле Land Rover'
        elif re.search(r'\bpr[^a-zA-Z]', brand.lower()):
            card['brand'] = 'В стиле Porsche'
        elif 'vossen' in brand.lower():
            card['brand'] = 'В стиле Vossen'
        elif 'DiM' in brand:
            card['brand'] = 'FUEL'
        else:
            card['brand'] = f'Dakar{card["id"]}'
            counter += 1

        card['model'] = card['desc']
        card['model'] = re.sub(r"\(\S*\)", '', card['model'])
        card['model'] = re.sub(r"\bАрт\sKHW\S*", '', card['model'])
        card['model'] = re.sub(r"\bАрт\sORG\S*", '', card['model'])
        

        card['model'] = card['model'].replace(f"{card['width']}j-{card['diameter']}\"", '')\
            .replace(f"{card['pcd'].replace('/', '*')}", '')\
            .replace(f" {card['et']} ", '').replace(card['color'], '')\
            .replace(f"{card['dia']}", '').replace('Black', '')\
            .replace('GMF', '').replace('Full', '')\
            .replace(card['color'], '').replace('5674)', '')\
            .replace('9j-18"  43  MBLC', '').replace('5*120', '')\
            .replace('11.2', '').replace('16.1', '').replace('Bl/P', '')\
            .replace('перед', '').replace('SMBL', '')\
            .replace('/27', '').replace('Vossen', '')\
            .replace('9j-18"', '')\
            .replace('KC777', '')\
            .replace('Dakar', '').replace('BFM', '').replace('Khomen Wheels', '')\
            .replace('Диск', '').replace('-FP', '').replace('11.1', '')\
            .replace('Matt', '').replace('Чёрный', '').replace('1.1', '').strip()
        card['model'] = re.sub(" +", " ", card['model']).strip()



    remove_cards = []
    for card in cards:
        if re.search(r"\dL", card['model']):
            for card2 in cards:
                if card['model'] == card2['model'].replace('R', 'L') and card['id'] != card2['id']:
                    if card['color'] == card2['color'] and card['width'] == card2['width']\
                    and card['diameter'] == card2['diameter'] and card['pcd'] == card2['pcd']\
                    and card['et'] == card2['et'] and card['dia'] == card2['dia']:
                        card['model'] = card['model'].replace('L', '')
                        remove_cards.append(card2)

    if len(remove_cards) > 0:
        for card in remove_cards:
            cards.remove(card)

    return cards




def parse_dakar_xlsx(input_file_path:str, photo_path: str, photo_url: str):
    """Reads the saved xlsx file and generates product cards. In case of success
    saves the product cards in cards_id.pkl, deletes the xlsx input file and returns
    a list with product cards.
    
    :param input_file_path: a path to the xlsx file.
    :param photo_path: a string with the path to the directory 
        where the photo will be saved.
    :param photo_url: a string with a URL for photos.
    :return: a list with product cards or zero if error occured. 
    """

    if os.path.exists(input_file_path) and os.path.isfile(input_file_path):
        logging.debug("<parse_dakar_xlsx> Loading xlsx file from " + input_file_path)
    else:
        raise Exception(f'\n<parse_dakar_xlsx> File {input_file_path} not exists, stop parsing')

    card_id_list = []

    cards_id_path = check_client_dir('cards_id') + '/cards_id.pkl' 
    if os.path.exists(cards_id_path) and os.path.isfile(cards_id_path):
        with open(cards_id_path, 'rb') as file:
            card_id_list = pickle.load(file)
            logging.debug('<parse_dakar_xlsx> succes read file')

    wb = load_workbook(input_file_path)
    ws = wb.active
    #calling the image_loader
    image_loader = SheetImageLoader(ws)

    card_list = []

    # set start index
    start_index = 0
    for index, row in enumerate(ws.rows):
        if row[1].value == 1:
            start_index = index
            break

    # check header
    for index, row in enumerate(ws.rows):
        if row[1].value == '№ п/п':
            if 'одель' in row[2].value and 'вет' in row[4].value:
                if 'ирина' in row[5].value and 'иаметр' in row[6].value:
                    if 'PCD' in row[7].value and 'ET' in row[8].value and 'DIA' in row[9].value:
                        if 'статок' in row[10].value and 'ена' in row[12].value and 'кция' in row[13].value:
                            break
                        else:
                            raise Exception(f'\n<parse_dakar_xlsx> header error: остаток/цена/акция')
                    else:
                        raise Exception(f'\n<parse_dakar_xlsx> header error: pcd/et/dia')
                else:
                    raise Exception(f'\n<parse_dakar_xlsx> header error: ширина/диаметр')
            else:
                raise Exception(f'\n<parse_dakar_xlsx> header error: модель/цвет')
            
    if start_index == 0:
        raise Exception(f'\n<parse_dakar_xlsx> start index not found')
    
    # collect cards from sheet
    for index, row in enumerate(ws.rows):
        if index >= start_index:
            if row[1].value is not None and isinstance(row[1].value, int):
                balance = try_parse(row[10].value)
                if balance != 0 and balance is not None:
                    card = {}
                    # if the supplier has more than 8 pieces
                    if balance >= 8:
                        if row[2].value is not None and 'dws' in row[2].value.lower():
                            card['desc'] = row[2].value
                        else:
                            continue
                        if row[4].value is not None:
                            card['color'] = row[4].value
                        else:
                            card['color'] = False
                        if row[5].value is not None:
                            card['width'] = row[5].value
                        else:
                            continue
                        if row[6].value is not None:
                            card['diameter'] = row[6].value
                        else:
                            continue
                        if row[7].value is not None:
                            card['pcd'] = row[7].value
                            pcd_arr = row[7].value.split('/')
                            if len(pcd_arr) == 2:
                                card['bolts_count'] = pcd_arr[0]
                                card['bolts_spacing'] = pcd_arr[1]
                            else:
                                continue
                        else:
                            continue
                        if row[8].value is not None:
                            card['et'] = row[8].value
                        else:
                            continue
                        if row[9].value is not None:
                            card['dia'] = row[9].value
                        else:
                            continue
                        if row[12].value is not None:
                            card['price'] = row[12].value
                        else:
                            continue
                        
                        card['balance'] = balance

                        if len(card_id_list) > 0:
                            for card_id in card_id_list:
                                if card['desc'] == card_id['desc']:
                                    card['id'] = card_id['id']
                                    break
                        else:
                            card['id'] = f'420{row[1].value}'
                            card_id_list.append({'desc' : card['desc'], 'id' : card['id']})
                        if 'id' not in card:
                            if len(card_id_list) > 0:
                                i = 0
                                for card_id in card_id_list:
                                    if card_id['id'] == f'420{row[1].value}':
                                        card['id'] = f'{random.randint(100, 999)}{row[1].value}'
                                        i += 1
                                        break
                                if i == 0:
                                    card['id'] = f'420{row[1].value}'
                                card_id_list.append({'desc' : card['desc'], 'id' : card['id']})
                        
                        if card['id'] == '852212':
                            continue
                        
                        card['rim_type'] = 'Литой'
                        if image_loader.image_in(f'L{index + 1}'):
                            image = image_loader.get(f'L{index + 1}')
                        else:
                            logging.info(f'<parse_dakar_xlsx> no image in L{{index + 1}}')
                            continue
                        #saving the image
                        image.save(f'{photo_path}{card["id"]}.jpg')
                        card['photo'] = f'{photo_url}{card["id"]}.jpg'
                        
                        card_list.append(card)
            else:
                continue
    
    wb.close()
    # os.remove(input_file_path)

    if len(card_id_list) > 0:
        path = check_client_dir('cards_id') + '/' 
        
        with open(path+'cards_id.pkl', 'wb') as file:
            pickle.dump(card_id_list, file)

    if len(card_list) > 0:
        result_list = parse_models(card_list)
        path = check_client_dir('xls') + '/' + datetime.datetime.today().strftime("%d-%m-%Y") + '/'
        if not os.path.exists(path):
            os.makedirs(path)
        with open(path+'cards.pkl', 'wb') as file:
            pickle.dump(result_list, file)
        logging.info(f"<parse_dakar_xlsx> dakar cards: {len(result_list)}")
        return result_list
    else:
        logging.error(f"<parse_dakar_xlsx> cards_list is empty")
        return 0
    
