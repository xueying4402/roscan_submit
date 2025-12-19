# from urllib.request import urlopen
# from urllib.request import Request
import requests as rq
import datetime
import json
import sys
sys.path.append("/root/research/roscan/roscan/roscan")
from roscan.lib.config import *
import logging
import statistics
import time


class RequestSender:
    _logger = logging.getLogger('RequestSender')

    @staticmethod
    def send_request(url, params=None):
        max_retries = 3  # 
        retry_count = 0
        error_info = ''

        while retry_count < max_retries:
            try:
                header = get_header()
                RequestSender._logger.debug(f"header: {header['Authorization']}")
                RequestSender._logger.debug(f"url start: {url}")
                response = rq.get(url, headers=header, params=params)
                response.raise_for_status()
                RequestSender._logger.debug(f"url end: {url}")
                result = response.json()
                return result
                # req = Request(url, headers=header)
                # response = urlopen(req).read()
                # if len(response) == 0:
                #     result = response
                # else:
                #     result = json.loads(response.decode())
            except rq.exceptions.RequestException as e:
                error_info = e
                RequestSender._logger.warning(f"header: {header['Authorization']}\t url: {url}\t exception: {e}")
                retry_count += 1
                if retry_count == 2:
                    RequestSender.check_remaining_token()
            except Exception as e:
                error_info = e
                RequestSender._logger.warning(f"header: {header['Authorization']}\t url: {url}")
                retry_count += 1
                if retry_count == 2:
                    RequestSender.check_remaining_token()
        
        if retry_count == 3:
            RequestSender._logger.critical(f"header: {header['Authorization']}\t url: {url}")
            raise RuntimeError(f"try url two times error: {url} Error: {error_info}")
        
    @staticmethod
    def send_diff_request(url, params=None):
        max_retries = 3  # 
        retry_count = 0
        error_info = ''

        while retry_count < max_retries:
            try:
                header = get_header(header_accept='application/vnd.github.diff')
                RequestSender._logger.debug(f"header: {header['Authorization']}")
                RequestSender._logger.debug(f"url start: {url}")
                response = rq.get(url, headers=header, params=params)
                response.raise_for_status()
                RequestSender._logger.debug(f"url end: {url}")
                # result = response.json()
                return response.text
                # req = Request(url, headers=header)
                # response = urlopen(req).read()
                # if len(response) == 0:
                #     result = response
                # else:
                #     result = json.loads(response.decode())
            except rq.exceptions.RequestException as e:
                error_info = e
                RequestSender._logger.warning(f"header: {header['Authorization']}\t url: {url}\t exception: {e}")
                retry_count += 1
                if retry_count == 2:
                    RequestSender.check_remaining_token()
            except Exception as e:
                error_info = e
                RequestSender._logger.warning(f"header: {header['Authorization']}\t url: {url}")
                retry_count += 1
                if retry_count == 2:
                    RequestSender.check_remaining_token()
        
        if retry_count == 3:
            RequestSender._logger.critical(f"header: {header['Authorization']}\t url: {url}")
            raise RuntimeError(f"try url two times error: {url} Error: {error_info}")



    @classmethod
    def get_logger(cls):
        return cls._logger

    @classmethod
    def set_logger(cls, logger):
        cls._logger = logger

    @classmethod
    def invoke_info(cls, info):
        cls._logger.info(info)

    @classmethod
    def invoke_warn(cls, info):
        cls._logger.warning(info)


    @staticmethod
    def check_useful_token():
        without_token_header = {
            'User-Agent': 'Opera/9.80 (Macintosh; Intel Mac OS X 10.6.8; U; fr) Presto/2.9.168 Version/11.52',
            'Content-Type':'application/json',
            'Accept':'application/json',
            'X-GitHub-Api-Version': '2022-11-28',
            'X-Accepted-Github-Permissions': 'issues=read,pull-requests=read'
            }
        without_head_response = rq.get('https://api.github.com/repos/ros-sports/r2r_spl/issues/20/timeline', headers=without_token_header)
        without_head_result = without_head_response.json()
        for author_token in Authorization_token:
            author_token = 'token ' + author_token
            headers = {
                'User-Agent': 'Opera/9.80 (Macintosh; Intel Mac OS X 10.6.8; U; fr) Presto/2.9.168 Version/11.52',
                'Authorization': author_token,
                'Content-Type':'application/json',
                'Accept':'application/json',
                'X-GitHub-Api-Version': '2022-11-28',
                'X-Accepted-Github-Permissions': 'issues=read,pull-requests=read'
                }
            response = rq.get('https://api.github.com/rate_limit', headers=headers)
            result = response.json()
            try:
                if result["resources"]["core"]["limit"] != 5000:
                    RequestSender._logger.info("unuseful token: ", author_token)
                RequestSender._logger.info("token remaing: %s" % result["resources"]["core"]["remaining"])
            except:
                RequestSender._logger.info(f"unuseful token: {author_token}, \t result: {result}")
            response = rq.get('https://api.github.com/repos/ros-sports/r2r_spl/issues/20/timeline', headers=headers)
            result = response.json()
            if len(without_head_result) != len(result) and len(result) < 16:
                RequestSender._logger.info(f"valid permission: {author_token}")
    
    
    @staticmethod
    def check_remaining_token():
        need_check = True
        while need_check:
            remainings = []
            for author_token in Authorization_token:
                author_token = 'token ' + author_token
                headers = {
                    'User-Agent': 'Opera/9.80 (Macintosh; Intel Mac OS X 10.6.8; U; fr) Presto/2.9.168 Version/11.52',
                    'Authorization': author_token,
                    'Content-Type':'application/json',
                    'Accept':'application/json',
                    'X-GitHub-Api-Version': '2022-11-28',
                    'X-Accepted-Github-Permissions': 'issues=read,pull-requests=read'
                    }
                response = rq.get('https://api.github.com/rate_limit', headers=headers)
                result = response.json()
                try:
                    if result["resources"]["core"]["limit"] != 5000:
                        RequestSender._logger.info(f"unuseful token: {author_token}")
                    remaining:int = result["resources"]["core"]["remaining"]
                except:
                    RequestSender._logger.info(f"unuseful token: {author_token}, \t result: {result}")
                    remaining = 0
                remainings.append(remaining)
            result = statistics.mean(remainings)
            RequestSender._logger.info(f"remaing token: {result}")
            if result > 1000:
                need_check = False
            else:
                time.sleep(300)

# token，，
logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    RequestSender.check_useful_token()
    RequestSender.check_remaining_token()