from utils.check_dir import check_client_dir, check_xml_dir
import time
import os

def record_xml(cards:list, filename: str):
    """Writes data from the list of product cards to an xml file.

    :param cards: a list with product cards.
    :return: 1 if the recording is successful. 
    """
    output_xml_filename_path = os.path.join(check_xml_dir('xml_data'), filename)
    
    cur_date = time.strftime("%Y%m%d-%H%M%S")
    backup_xml_path = os.path.join(check_client_dir('backup_xml'), cur_date + '_' + filename)

    with open(output_xml_filename_path, 'w', encoding='utf-8') as xml:
        xml.write('<data>\n')
        for card in cards:
            xml.write(f'<rims id="{card["id"]}">\n')
            for key in card:
                if isinstance(card[key], str):
                    if '<' in card[key]:
                        card[key] = card[key].replace('<', '&lt')
                    if '>' in card[key]:
                        card[key] = card[key].replace('>', '&gt')
                    if '&' in card[key]:
                        card[key] = card[key].replace('&', '&amp;')
                if key != 'id' and key != 'pcd':
                    xml.write(f'<{key}>{card[key]}</{key}>\n')
            xml.write('</rims>\n')
            if card != cards[-1]:
                xml.write('\n')
        xml.write('</data>')
    
    os.popen(f'cp {output_xml_filename_path} {backup_xml_path}')
    return 1
    