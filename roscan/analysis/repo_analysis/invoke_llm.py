from openai import OpenAI
from roscan.analysis.repo_analysis.llm_prompt import *
import random
import openai
import logging
from roscan.lib.send_request import RequestSender
import time


def should_invoke_llm():
    raise RuntimeError("NotImplementedError: ")
    pass

def get_llm_key():
    llm_key = []

def get_llm_key_for_gpt4():
    llm_key = []
    return random.choice(llm_key)

def get_llm_rpc():
    llm_rpc = []
    return random.choice(llm_rpc)

def analyze_issue_with_gpt4(system_message, issue_content, use_gpt4=False):
    completion = None
    retries = 0
    max_retries = 2
    # headers = {
    #     "Authorization": f"Bearer {api_key}"
    # }
    url = f"{get_llm_rpc()}"
    if use_gpt4:
        api_key = get_llm_key_for_gpt4()
    else:
        api_key = get_llm_key()
    client = OpenAI(api_key=api_key, base_url=url)
    message = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": issue_content},
    ]
    while completion is None and retries < max_retries:
        try:
            completion = client.chat.completions.create(model="gpt-4o-2024-08-06", messages=message, temperature=0.7)
            print(f"completion: {completion} \n\n\ncontent: {completion.choices[0].message.content}")
        except openai.OpenAIError as e:
            if isinstance(e, openai.BadRequestError):
                RequestSender.invoke_info("Request invalid")
                print(e)
                RequestSender.invoke_info(e)
                raise Exception("Invalid API Request")
            elif isinstance(e, openai.RateLimitError):
                print("Rate limit exceeded. Waiting...")
                RequestSender.invoke_info("Rate limit exceeded. Waiting...")
                print(e)
                RequestSender.invoke_info(e)
                time.sleep(5)
            elif isinstance(e, openai.APIConnectionError):
                print("API connection error. Waiting...")
                RequestSender.invoke_info("API connection error. Waiting...")
                print(e)
                RequestSender.invoke_info(e)
                time.sleep(5)
            else:
                print("Unknown error. Waiting...")
                RequestSender.invoke_info("Unknown error. Waiting...")
                print(e)
                RequestSender.invoke_info(e)
                time.sleep(1)
            
        retries += 1
    return completion.choices[0].message.content
    
def invoke_llm(bug_prompt_content):
    prompt_content = question_base_message + bug_prompt_content
    return analyze_issue_with_gpt4(system_message=system_message, issue_content=prompt_content)


def main():
    prompt_content = question_base_message
    for path in [
                 ]:
        with open(path, 'r') as file:
            prompt_content += file.read()
        print(f"path: {path}")
        analyze_issue_with_gpt4(system_message=system_message, issue_content=prompt_content)

if __name__ == "__main__":
    main()
