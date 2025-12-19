from analysis.redebug import common
from collections import namedtuple
import mimetypes


Patch_info_for_diff = namedtuple('Patch_info_for_diff', ['file_path', 'file_ext','normlized_lines', 'hash_list'])


def normalize(source:str, ext):
    '''
    Normalize a source file
    '''
    # Language-specific optimization
    if ext == common.FileExt.C or ext == common.FileExt.Java:
        norm_lines = []
        for c in common.c_regex.finditer(source):
            if c.group('noncomment'):
                norm_lines.append(c.group('noncomment'))
            elif c.group('multilinecomment'):
                newlines_cnt = c.group('multilinecomment').count('\n')
                while newlines_cnt:
                    norm_lines.append('\n')
                    newlines_cnt -= 1
        source = ''.join(norm_lines)
    elif ext == common.FileExt.ShellScript or ext == common.FileExt.Python:
        source = ''.join([c.group('noncomment') for c in common.shellscript_regex.finditer(source) if c.group('noncomment')])
    elif ext == common.FileExt.Perl:
        source = ''.join([c.group('noncomment') for c in common.perl_regex.finditer(source) if c.group('noncomment')])
    elif ext == common.FileExt.PHP:
        norm_lines = []
        for c in common.php_regex.finditer(source):
            if c.group('noncomment'):
                norm_lines.append(c.group('noncomment'))
            elif c.group('multilinecomment'):
                newlines_cnt = c.group('multilinecomment').count('\n')
                while newlines_cnt:
                    norm_lines.append('\n')
                    newlines_cnt -= 1
        source = ''.join(norm_lines)
    elif ext == common.FileExt.Ruby:
        norm_lines = []
        for c in common.ruby_regex.finditer(source):
            if c.group('noncomment'):
                norm_lines.append(c.group('noncomment'))
            elif c.group('multilinecomment'):
                newlines_cnt = c.group('multilinecomment').count('\n')
                while newlines_cnt:
                    norm_lines.append('\n')
                    newlines_cnt -= 1
        source = ''.join(norm_lines)

    # Remove whitespaces except newlines
    source = common.whitespaces_regex.sub("", source)
    # Convert into lowercases
    return source.lower()

def normalize_for_patch(patch, ext):
    '''
    Normalize a patch file
    '''
    # Language-specific optimization
    if ext == common.FileExt.C or ext == common.FileExt.Java:
        patch = ''.join([c.group('noncomment') for c in common.c_regex.finditer(patch) if c.group('noncomment')])
        patch = ''.join([c.group('noncomment') for c in common.c_partial_comment_regex.finditer(patch) if c.group('noncomment')])
    elif ext == common.FileExt.ShellScript or ext == common.FileExt.Python:
        patch = ''.join([c.group('noncomment') for c in common.shellscript_regex.finditer(patch) if c.group('noncomment')])
    elif ext == common.FileExt.Perl:
        patch = ''.join([c.group('noncomment') for c in common.perl_regex.finditer(patch) if c.group('noncomment')])
    elif ext == common.FileExt.PHP:
        patch = ''.join([c.group('noncomment') for c in common.php_regex.finditer(patch) if c.group('noncomment')])
        patch = ''.join([c.group('noncomment') for c in common.c_partial_comment_regex.finditer(patch) if c.group('noncomment')])
    elif ext == common.FileExt.Ruby:
        patch = ''.join([c.group('noncomment') for c in common.ruby_regex.finditer(patch) if c.group('noncomment')])
        patch = ''.join([c.group('noncomment') for c in common.ruby_partial_comment_regex.finditer(patch) if c.group('noncomment')])

    # Remove whitespaces except newlines
    patch = common.whitespaces_regex.sub("", patch)
    # Convert into lowercases
    return patch.lower()


def get_file_type(sub_type):
    '''
    Determine a file type based upon sub_type (magic module)
    '''
    magic_ext = None
    if sub_type.startswith('x-c'):
        magic_ext = common.FileExt.C
    elif sub_type == 'x-java':
        magic_ext = common.FileExt.Java
    elif sub_type == 'x-shellscript':
        magic_ext = common.FileExt.ShellScript
    elif sub_type == 'x-perl':
        magic_ext = common.FileExt.Perl
    elif sub_type == 'x-python' or sub_type == 'x-script.python':
        magic_ext = common.FileExt.Python
    elif sub_type == 'x-php':
        magic_ext = common.FileExt.PHP
    elif sub_type == 'x-ruby':
        magic_ext = common.FileExt.Ruby
    else:
        magic_ext = common.FileExt.Text
    return magic_ext

def get_file_type_from_path(file_path):
    '''
    Guess a file type based upon a file extension (mimetypes module)
    '''
    file_type, encoding = mimetypes.guess_type(file_path)
    magic_ext = None
    if file_type is None:
        magic_ext = common.FileExt.Text
    else:
        main_type, sub_type = file_type.split('/')
        if sub_type.startswith('x-c'):
            magic_ext = common.FileExt.C
        elif sub_type == 'x-java':
            magic_ext = common.FileExt.Java
        elif sub_type == 'x-sh':
            magic_ext = common.FileExt.ShellScript
        elif sub_type == 'x-perl':
            magic_ext = common.FileExt.Perl
        elif sub_type == 'x-python':
            magic_ext = common.FileExt.Python
        elif sub_type == 'x-httpd-php':
            magic_ext = common.FileExt.PHP
        elif sub_type == 'x-ruby':
            magic_ext = common.FileExt.Ruby
        else:
            magic_ext = common.FileExt.Text
    return magic_ext


def normalize_add_lines_for_commit_file(str_data:str, magic_ext):
    add_lines = []
    for line in str_data.splitlines():
        if line.startswith('+++ '):
            continue

        elif line.startswith('+'):
            # normlines
            add_lines.append(line[1:])
    
    # ：file.readlines()，file.read()+splitlines()
    add_norm_lines = normalize_for_patch('\n'.join(add_lines), magic_ext).split()
    return add_norm_lines


def normalize_delete_lines_for_commit(str_data:str):
    delete_lines = []
    patch_list = []
    process_flag = False

    for line in str_data.splitlines():
        if line.startswith('--- '):
            if delete_lines:
                diff_norm_lines = normalize('\n'.join(delete_lines), magic_ext).split()
                hash_list = build_hash_list(diff_norm_lines)
                patch_list.append(Patch_info_for_diff(diff_file, magic_ext, diff_norm_lines, hash_list))

            delete_lines.clear()

            diff_path = line.split()[1]
            if diff_path == '/dev/null':
                process_flag = False
            else:
                process_flag = True
                diff_cnt = 0
                diff_file = diff_path[2:]
                magic_ext = get_file_type_from_path(diff_file)

        elif process_flag:
            if line.startswith('+++ '):
                diff_path = line.split()[1]
                if diff_path == '/dev/null':
                    process_flag = False

            elif line.startswith('-'):
                delete_lines.append(line[1:])

    if delete_lines:
        diff_norm_lines = normalize('\n'.join(delete_lines), magic_ext).split()
        hash_list = build_hash_list(diff_norm_lines)
        patch_list.append(Patch_info_for_diff(diff_file, magic_ext, diff_norm_lines, hash_list))

    return patch_list

def build_hash_list(diff_norm_lines):
    '''
    Build a hash list
    '''
    hash_list = []
    # 1
    num_ngram = len(diff_norm_lines)
    for i in range(0, num_ngram):
        ngram = ''.join(diff_norm_lines[i:i + 1])
        hash1 = common.fnv1a_hash(ngram) & (2097152 - 1)
        hash2 = common.djb2_hash(ngram) & (2097152 - 1)
        hash3 = common.sdbm_hash(ngram) & (2097152 - 1)
        hash_list.append(hash1)
        hash_list.append(hash2)
        hash_list.append(hash3)
    return hash_list
