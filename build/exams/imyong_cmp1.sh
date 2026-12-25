#!/bin/bash
p="$1"; t="$p.c.pdf"
gs -q -dNOPAUSE -dBATCH -sDEVICE=pdfwrite -dPDFSETTINGS=/ebook -dColorImageResolution=130 -dGrayImageResolution=150 -dDownsampleColorImages=true -sOutputFile="$t" "$p" 2>/dev/null
if [ -s "$t" ] && [ $(stat -c%s "$t") -lt $(( $(stat -c%s "$p") * 85 / 100 )) ]; then mv "$t" "$p"; else rm -f "$t"; fi
