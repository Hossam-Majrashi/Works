"""Safe document blocks for the multilingual reader; executable code stays untouched."""
import re

def blocks(markdown):
    result=[];paragraph=[];code=None
    def flush():
        if paragraph:result.append({'kind':'p','text':' '.join(paragraph)});paragraph.clear()
    for line in markdown.splitlines():
        if line.startswith('```'):
            flush()
            if code is None:code=[]
            else:result.append({'kind':'code','text':'\n'.join(code)});code=None
        elif code is not None:code.append(line)
        elif not line.strip():flush()
        elif line.startswith('#'):
            flush();level=len(line)-len(line.lstrip('#'));result.append({'kind':'heading','level':min(level,4),'text':line[level:].strip()})
        elif line.startswith(('- ','* ')):
            flush();result.append({'kind':'item','text':line[2:].strip()})
        elif line.startswith('|'):
            flush()
            if not re.fullmatch(r'[\s|:\-]+',line):result.append({'kind':'row','cells':[c.strip() for c in line.strip('|').split('|')]})
        else:paragraph.append(line.strip())
    flush()
    if code is not None:result.append({'kind':'code','text':'\n'.join(code)})
    return result
