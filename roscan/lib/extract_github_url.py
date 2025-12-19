from urllib.parse import parse_qs, urlencode, urlparse, urlunparse
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.github_api.ros_repo import ROSPackage
from lib.send_request import *
import re

def extract_github_info(github_link):
    #  GitHub  owner、name  commit_hash
    pattern = r"https:\/\/github\.com\/([^\/]+)\/([^\/]+)\/commit\/(\w+)"

    match = re.match(pattern, github_link)
    if match:
        owner = match.group(1)
        name = match.group(2)
        commit_hash = match.group(3)
        return owner, name, commit_hash
    else:
        return None, None, None
    
def extract_github_api_commit_info(github_api_url):
    #  GitHub API  owner、name  commit_hash
    pattern = r"https:\/\/api\.github\.com\/repos\/([a-zA-Z0-9_-]+)\/([a-zA-Z0-9_-]+)\/commits\/([a-f0-9]+)"
    
    match = re.search(pattern, github_api_url)
    if match:
        owner = match.group(1)
        name = match.group(2)
        commit_hash = match.group(3)
        return owner, name, commit_hash
    else:
        return None, None, None
    
api_base_url = 'https://api.github.com/repos/{owner}/{name}/commits/{commit_hash}'

def set_commit_api_url(owner, name, commit_hash):
    return api_base_url.format(owner=owner, name=name, commit_hash=commit_hash)


# URL
web_base_url = 'https://github.com/{owner}/{name}/commit/{commit_hash}'

def set_commit_web_url(owner, name, commit_hash):
    """
    GitHubURL。

    :
    owner (str): 
    name (str): 
    commit_hash (str): 

    :
    str: GitHubURL
    """
    return web_base_url.format(owner=owner, name=name, commit_hash=commit_hash)

def api_url_to_web_url(api_url):
    match = re.match(r'https://api.github.com/repos/([^/]+)/([^/]+)/commits/([^/]+)', api_url)
    if not match:
        return None

    owner, name, commit_hash = match.groups()
    return set_commit_web_url(owner, name, commit_hash)

def web_url_to_api_url(web_url):
    owner, name, commit_hash = extract_github_info(web_url)
    
    if owner is not None and name is not None:
        return set_commit_api_url(owner, name, commit_hash)
    else:
        return ""
    
def set_url_page(url, page):
    parsed_url = urlparse(url)
    query_params = parse_qs(parsed_url.query)

    # 
    query_params["page"] = [str(page)]

    #  URL
    new_query_string = urlencode(query_params, doseq=True)
    new_url = urlunparse(parsed_url._replace(query=new_query_string))

    return new_url

def set_page_with_page(url, page):
    parsed_url = urlparse(url)
    query_params = parse_qs(parsed_url.query)

    # 
    query_params["page"] = [str(page)]

    #  URL
    new_query_string = urlencode(query_params, doseq=True)
    new_url = urlunparse(parsed_url._replace(query=new_query_string))

    return new_url

def extract_owner_and_name_from_github_url(github_url):
    # ownername
    pattern = r"https:\/\/github\.com\/([a-zA-Z0-9_-]+)\/([a-zA-Z0-9_-]+)"

    # URLownername
    match = re.search(pattern, github_url)
    if match:
        owner = match.group(1)
        name = match.group(2)
        return owner, name
    else:
        return None, None

def extract_owner_and_name_from_github_api_url(github_url):
    # ownername
    pattern = r"https:\/\/api\.github\.com\/repos\/([a-zA-Z0-9_-]+)\/([a-zA-Z0-9_-]+)"

    # URLownername
    match = re.search(pattern, github_url)
    if match:
        owner = match.group(1)
        name = match.group(2)
        return owner, name
    else:
        return None, None

# 
if __name__ == "__main__":
    github_link = "https://github.com/eProsima/Fast-DDS/commit/b11763fa5cf7d9eec593d03040a335549870ce56"
    owner, name, commit_hash = extract_github_info(github_link)

    print("Owner:", owner)
    print("Name:", name)
    print("Commit Hash:", commit_hash)

    # 
    url = "http://example.com/?param1=value1&param2=value2&page=1"
    new_url1 = set_url_page(url, 2)
    new_url2 = set_page_with_page(url, 3)

    print("New URL (set_url_page):", new_url1)
    print("New URL (set_page_with_page):", new_url2)