import io
src = io.open(r'C:\Users\KSACLab\.openclaw\workspace\taipei_food_nav\build.py', encoding='utf-8').read()
# find the card_html function
i = src.find('def card_html')
print(src[i:i+1500])