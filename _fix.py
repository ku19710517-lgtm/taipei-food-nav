# -*- coding: utf-8 -*-
"""Fix the \\u{...} escapes in build.py - replace with actual emoji chars."""
import io

PATH = r'C:\Users\KSACLab\.openclaw\workspace\taipei_food_nav\build.py'
src = io.open(PATH, encoding='utf-8').read()

# Replace \\u{1F4CD} with actual pin emoji
src = src.replace('\\u{1F4CD}', '\U0001F4CD')
# Replace \\u{1F504} with actual refresh emoji
src = src.replace('\\u{1F504}', '\U0001F504')

io.open(PATH, 'w', encoding='utf-8').write(src)
print("FIX OK")