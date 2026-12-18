"""PDF--> clean page text -> chunks. no ML, no network pure and testable"""

import re
import statistics
from dataclasses import dataclass

import pymupdf

class ParsingError(Exception):
    """Raised when a PDF has no usable text(e.g. it is a scanned page)"""


@dataclass
class Page:
    number:int #1-based, matches what a human sees in PDF viewer 
    text:str

@dataclass
class Chunk:
    page:int  # which page this chunk came from ( for citations)
    index:int   # position of chunk within the page
    text:str

def clean_text(raw:str)->str:
    """Collapse runs of spaces, strip each line, and squash 3+ blank lines into one."""
    lines=[re.sub(r"[ \t]+"," ",line).strip() for line in raw.splitlines()]
    text="\n".join(lines)
    return re.sub(r"\n{3,}","\n\n",text).strip()

def parse_pdf(data:bytes,min_chars_per_page:int)->list[Page]:
    pages=[]
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        for i,page in enumerate(doc, start=1):
            text=clean_text(page.get_text("text"))
            if text:
                pages.append(Page(number=i,text=text))

    if not pages:
        raise ParsingError("No text found in this PDF")


    #scanned pdf often still contain a little text (stamps, footers), so 
    # "has any text" is not enough. Check how much text a typical page has.

    median_chars=statistics.median(len(p.text) for p in pages)
    if median_chars < min_chars_per_page:
        raise ParsingError(
            f"Only ~{int(median_chars)} characters per page. "
            "Probably a scanned PDF (needs OCR)"
        )

    return pages


def chunk_text(text:str, size:int, overlap:int)->list[str]:
    """Split text into ~size-char chunks, preferring paragraph/line/sentence breaks"""

    chunks,start,n=[],0,len(text)
    while start<n:
        end=min(start+size,n)
        if end<n:
            window=text[start:end]

            for sep in ("\n\n","\n","."," "):
                cut=window.rfind(sep)
                if cut>size//2:
                    end=start+cut+len(sep)
                    break
        piece=text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end>=n:
            break
        start=max(end-overlap,start+1) #step back for overlap, always move forward
    return chunks


def chunk_pages(pages:list[Page],size:int,overlap:int)->list[Chunk]:
    return[
        Chunk(page=p.number, index=i,text=t)
        for p in pages
        for i,t in enumerate(chunk_text(p.text,size,overlap))
    ]