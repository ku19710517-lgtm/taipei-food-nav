import io
src = io.open(r'C:\Users\KSACLab\.openclaw\workspace\taipei_food_nav\build.py', encoding='utf-8').read()
i = src.find('class="tab')
print(src[max(0, i - 800):i + 800])