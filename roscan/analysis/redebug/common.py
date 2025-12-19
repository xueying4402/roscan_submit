import os
import re
from collections import namedtuple
import sys
sys.path.append("/root/research/roscan/roscan/roscan")
from analysis.redebug import redebug_config
# global variables
# ngram_size = 4
# context_line = 10
# verbose_mode = False
# magic_cookie = None
# bloomfilter_size = 2097152
# min_mn_ratio = 32




# 
# origin_linenorm_lines：orig_linesstr, norm_lineslist
PatchInfo = namedtuple('PatchInfo', ['file_path', 'file_ext', 'orig_lines', 'norm_lines', 'vul_lines', 'patched_norm_lines', 'patched_lines', 'hash_list', 'patched_hash_list','function_sig', 'has_remove_line', 'has_add_line'])
SourceInfo = namedtuple('SourceInfo', ['file_path', 'file_ext', 'orig_lines', 'norm_lines'])
ContextInfo = namedtuple('ContextInfo', ['source_id', 'prev_context_line', 'start_line', 'end_line', 'next_context_line'])

class FileExt:
    NonText = 0
    Text = 1
    C = 2
    Java = 3
    ShellScript = 4
    Python = 5
    Perl = 6
    PHP = 7
    Ruby = 8

# html escape characters
html_escape_dict = {'&': '&amp;', '>': '&gt;', '<': '&lt;', '"': '&quot;', '\'': '&apos;'}

# regex for comments
c_regex = re.compile(r'(?P<comment>//.*?$|[{}]+)|(?P<multilinecomment>/\*.*?\*/)|(?P<noncomment>\'(\\.|[^\\\'])*\'|"(\\.|[^\\"])*"|.[^/\'"{}]*)',
                     re.DOTALL | re.MULTILINE)
c_partial_comment_regex = re.compile(
    r'(?P<comment>/\*.*?$|^.*?\*/)|(?P<noncomment>\'(\\.|[^\\\'])*\'|"(\\.|[^\\"])*"|.[^/\'"{}]*)',
    re.DOTALL)
shellscript_regex = re.compile(r'(?P<comment>#.*?$)|(?P<noncomment>\'(\\.|[^\\\'])*\'|"(\\.|[^\\"])*"|.[^#\'"]*)',
                               re.DOTALL | re.MULTILINE)
perl_regex = re.compile(r'(?P<comment>#.*?$|[{}]+)|(?P<noncomment>\'(\\.|[^\\\'])*\'|"(\\.|[^\\"])*"|.[^#\'"{}]*)',
                        re.DOTALL | re.MULTILINE)
php_regex = re.compile(
    r'(?P<comment>#.*?$|//.*?$|[{}]+)|(?P<multilinecomment>/\*.*?\*/)|(?P<noncomment>\'(\\.|[^\\\'])*\'|"(\\.|[^\\"])*"|.[^#/\'"{}]*)',
    re.DOTALL | re.MULTILINE)
ruby_regex = re.compile(
    r'(?P<comment>#.*?$)|(?P<multilinecomment>=begin.*?=end)|(?P<noncomment>\'(\\.|[^\\\'])*\'|"(\\.|[^\\"])*"|.[^#=\'"]*)',
    re.DOTALL | re.MULTILINE)
ruby_partial_comment_regex = re.compile(
    r'(?P<comment>=begin.*?$|^.*?=end)|(?P<noncomment>\'(\\.|[^\\\'])*\'|"(\\.|[^\\"])*"|.[^#=\'"]*)', re.DOTALL)

# regex for whitespaces except newlines
whitespaces_regex = re.compile(r'[\t\x0b\x0c\r ]+')

def file_type(file_path):
    try:
        return redebug_config.get_magic_cookie().from_file(file_path)
    except AttributeError:
        return redebug_config.get_magic_cookie().file(file_path)


def verbose_print(text):
    if redebug_config.get_verbose_mode():
        print('%s' % text)


def fnv1a_hash(string):
    '''
    FNV-1a 32bit hash (http://isthe.com/chongo/tech/comp/fnv/)
    '''
    hash = 2166136261
    for c in string:
        hash ^= ord(c)
        hash *= 16777619
        hash &= 0xFFFFFFFF
    return hash

def djb2_hash(string):
    """
    djb2 hash (http://www.cse.yorku.ca/~oz/hash.html)
    """
    hash_value = 5381
    for c in string:
        hash_value = ((hash_value << 5) + hash_value) + ord(c)
        hash_value &= 0xFFFFFFFF
    return hash_value

def sdbm_hash(string):
    """
    sdbm hash (http://www.cse.yorku.ca/~oz/hash.html)
    """
    hash_value = 0
    for c in string:
        hash_value = ord(c) + (hash_value << 6) + (hash_value << 16) - hash_value
        hash_value &= 0xFFFFFFFF
    return hash_value


"""
http://programmers.stackexchange.com/questions/49550/which-hashing-algorithm-is-best-for-uniqueness-and-speed
http://www.partow.net/programming/hashfunctions/index.html
"""