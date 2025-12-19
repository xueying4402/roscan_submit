from analysis.repo_analysis.szz.abstract_szz import ImpactedFile
from typing import List
import html

def generate_html(pr_info: str, imp_files: List['ImpactedFile'], output_file: str):
    html_content = f"""
    <html>
    <head>
        <title>Bug Report</title>
        <style>
            .code-block {{
                white-space: pre;
                font-family: monospace;
                border: 1px solid black;
                padding: 10px;
                margin: 10px 0;
                background-color: #f9f9f9;
            }}
            .code-line {{
                display: block;
            }}
        </style>
    </head>
    <body>
        <h1>Content need to generate prompt</h1>
        <h2>[Bug Description]</h2>
        <p>{html.escape(pr_info)}</p>
    """

    for imp_file in imp_files:
        #  Vulnerable lines  Patched lines 
        vul_lines = ''.join(f'<span class="code-line">{html.escape(line)}</span>' for line in imp_file.patch_info.vul_lines if line.strip() != '')
        patched_lines = ''.join(f'<span class="code-line">{html.escape(line)}</span>' for line in imp_file.patch_info.patched_lines if line.strip() != '')

        #  HTML 
        match_result = ""
        if imp_file.exact_vul_match and imp_file.exact_patch_match:
            if len(imp_file.patch_info.norm_lines) > len(imp_file.patch_info.patched_norm_lines):
                match_result = "<p>Other branch is equal to [Vul lines]</p>"
            else:
                match_result = "<p>Other branch is equal to [Patched lines]</p>"
        elif not imp_file.has_add_remove:
            sim_match = ''.join(f'<span class="code-line">{html.escape(line)}</span>' for line in imp_file.sim_match_line_candidate if line.strip() != '')
            match_result = f"<div class='code-block'>{sim_match}</div>"
        elif imp_file.exact_vul_match:
            match_result = "<p>Other branch is equal to [Vul lines]</p>"
        elif imp_file.exact_patch_match:
            match_result = "<p>Other branch is equal to [Patched lines]</p>"
        elif imp_file.sim_match:
            sim_match = ''.join(f'<span class="code-line">{html.escape(line)}</span>' for line in imp_file.sim_match_line_candidate if line.strip() != '')
            match_result = f"<div class='code-block'>{sim_match}</div>"
        else:
            match_result = "<p>[No sim lines]</p>"

        #  HTML 
        html_content += f"""
        <h2>File: {html.escape(imp_file.file_path)}</h2>
        <h3>[Vul lines]</h3>
        <div class="code-block">{vul_lines}</div>
        <h3>[Patched lines]</h3>
        <div class="code-block">{patched_lines}</div>
        <h3>[Match Result]</h3>
        <div class="code-block">{match_result}</div>
        """

    html_content += """
    </body>
    </html>
    """

    #  HTML 
    with open(output_file, 'w') as file:
        file.write(html_content)