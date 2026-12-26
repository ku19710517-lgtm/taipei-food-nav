import io
src = io.open(r'C:\Users\KSACLab\.openclaw\workspace\taipei_food_nav\build.py', encoding='utf-8').read()
# find the problematic escape
i = src.find('\\u{1F4CD}')
print("u{1F4CD} at:", i)
if i >= 0:
    print(repr(src[i-20:i+50]))
# find all \\u{ patterns
import re
for m in re.finditer(r'\\u\{[0-9A-Fa-f]+\}', src):
    print("found:", repr(src[m.start()-10:m.start()+20]))