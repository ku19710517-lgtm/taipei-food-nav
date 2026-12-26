import io
src = io.open(r'C:\Users\KSACLab\.openclaw\workspace\taipei_food_nav\build.py', encoding='utf-8').read()
i = src.find('id="q"')
print(repr(src[i-10:i+120]))