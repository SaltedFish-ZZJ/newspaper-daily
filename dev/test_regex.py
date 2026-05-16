import re

html = '''
<a href="https://www.tmtpost.com/7989927.html">伯希和更名</a>
<a href="https://www.tmtpost.com/7989758.html">另一个文章</a>
'''

# 测试正则表达式
pattern = r'https://www\.tmtpost\.com/(\d+)(?:\.html)?'
matches = re.findall(pattern, html)
print(f"匹配结果: {matches}")

# 测试另一种方式
pattern2 = r'data-id="(\d+)"'
matches2 = re.findall(pattern2, html)
print(f"data-id匹配: {matches2}")

# 检查实际HTML
with open('tmtpost.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 查找所有tmtpost链接
tmtpost_links = re.findall(r'href="(https://www\.tmtpost\.com/\d+\.html)"', content)
print(f"找到 {len(tmtpost_links)} 个tmtpost链接")
for link in tmtpost_links[:5]:
    print(f"  - {link}")