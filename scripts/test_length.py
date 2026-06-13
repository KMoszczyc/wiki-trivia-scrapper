import requests
def get_length(title):
    params = {
        'action': 'query',
        'prop': 'info',
        'titles': title,
        'format': 'json'
    }
    r = requests.get('https://en.wikipedia.org/w/api.php', params=params, headers={'User-Agent': 'test'})
    pages = r.json().get('query', {}).get('pages', {})
    for page_id, page_data in pages.items():
        length = page_data.get('length')
        print(f'{title}: {length} bytes')
        
get_length('Hammurabi')
get_length('Jan Hus')
get_length('George Washington')
get_length('Jesus')
get_length('MrBeast')
