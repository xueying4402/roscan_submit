import random
from .globals import *
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
import re



def get_random_authorzation_token():
    random_authorzation_token = Authorization_token[random.randint(0, Authorization_token_length - 1)]
    return random_authorzation_token

def get_user_agent():
    random_user_agent = USER_AGENTS[random.randint(0, USER_AGENTS_LENGTH - 1)]
    return random_user_agent


def get_header(header_accept='application/vnd.github+json'):
    author_token = 'token ' + get_random_authorzation_token()
    headers = {
        'User-Agent': get_user_agent(),
        'Authorization': author_token,
        'Content-Type':'application/json',
        'Accept': header_accept,
        'X-GitHub-Api-Version': '2022-11-28',
        'X-Accepted-Github-Permissions': 'issues=read,pull-requests=read'
        }
    return headers


def modify_url_per_page(url):
    parsed_url = urlparse(url)
    query_params = parse_qs(parsed_url.query)

    #  per_page 
    query_params["per_page"] = ["100"]

    #  URL
    new_query_string = urlencode(query_params, doseq=True)
    updated_url = urlunparse(parsed_url._replace(query=new_query_string))

    return updated_url

_global_dict = {}


_global_dict["test_mode"] = False

def set_value(key, value):
    #
    _global_dict[key] = value

def get_value(key):
    #，
    try:
        return _global_dict[key]
    except:
        return None
    
def use_test_mode():
    set_value("test_mode", True)
    
    
def get_test_mode():
    return get_value("test_mode")

