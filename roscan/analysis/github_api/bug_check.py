# bug

# 
# yamlrosros,unlikelyproblematic
unlikely_file_extensions = ["md", "txt", "ini", "cfg", "conf", "json", "xml", "yml", "html",
                            "css", "jpg", "png", "gif", "doc", "docx", "pdf", "log", "rst", "gitignore"]
problematic_file_extensions = ["cpp", "h", "hpp", "cc", "cxx", "hxx", "py", "sh", "js", "ts", "java",
                                "cs", "rs", "go", "swift", "m", "mm", "kt", "php", "rb", "pl", "ps1", "sql",
                                "msg", "srv", "repos", "yaml", "urdf", "launch", "xsd", "mk", "patch"
                                ]
def is_potentially_problematic_file(file_path):
    file_extension = file_path.rsplit(".", 1)[-1].lower()
    if file_extension in problematic_file_extensions:
        return True
    if "cmake.in" in file_path:
        return True
    return False


def is_unlikely_to_have_bug_related_content(file_path):
    file_extension = file_path.rsplit(".", 1)[-1].lower()
    return file_extension in unlikely_file_extensions

def is_known_file_type(file_path):
    file_extension = file_path.rsplit(".", 1)[-1].lower()
    return file_extension in problematic_file_extensions or file_extension in unlikely_file_extensions


# 
def contains_bug_keywords(text):
    if not isinstance(text, str):
        # print(f"invalid keywords check: {text}")
        return False
    bug_keywords = ["fix", "bug", "issue", "error", "patch", "resolve", "debug", "crash", "flaw", "malfunction", 'problem']
    
    for keyword in bug_keywords:
        if keyword in text.lower():
            return True
    
    return False

if __name__ == "__main__":
    result = is_unlikely_to_have_bug_related_content("r2r_spl/r2r_spl/r2r_spl.py")
    print(result)