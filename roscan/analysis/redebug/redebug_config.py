# global variables
# ngram_size = 4
# context_line = 10
# verbose_mode = False
# magic_cookie = None
# bloomfilter_size = 2097152
# min_mn_ratio = 32
import magic



_redebug_global_dict = {}

def set_redebug_value(key, value):
    #
    _redebug_global_dict[key] = value

def get_redebug_value(key):
    #，
    try:
        return _redebug_global_dict[key]
    except:
        # print(''+key+'\r\n')
        return None
    
_redebug_global_dict["ngram_size"] = 4
_redebug_global_dict["context_line"] = 10
_redebug_global_dict["verbose_mode"] = False
_redebug_global_dict["magic_cookie"] = None
_redebug_global_dict["bloomfilter_size"] = 2097152
_redebug_global_dict["min_mn_ratio"] = 32

def set_magic_cookie():
    try:
        magic_cookie = magic.open(magic.MAGIC_MIME)
        magic_cookie.load()
    except AttributeError:
        magic_cookie = magic.Magic(mime=True, uncompress=True)
        
    set_redebug_value('magic_cookie', magic_cookie)
    
def get_magic_cookie():
    if get_redebug_value('magic_cookie') == None:
        set_magic_cookie()
    return get_redebug_value('magic_cookie')



def set_ngram_size(value):
    set_redebug_value("ngram_size", value)
    
def get_ngram_size():
    return get_redebug_value("ngram_size")

def set_context_line(value):
    set_redebug_value("context_line", value)
    
def get_context_line():
    return get_redebug_value("context_line")

def set_verbose_mode(value):
    set_redebug_value("verbose_mode", value)
    
def get_verbose_mode():
    return get_redebug_value("verbose_mode")

def set_min_mn_ratio(value):
    set_redebug_value("min_mn_ratio", value)
    
def get_min_mn_ratio():
    return get_redebug_value("min_mn_ratio")

def set_bloomfilter_size(value):
    set_redebug_value("bloomfilter_size", value)
    
def get_bloomfilter_size():
    return get_redebug_value("bloomfilter_size")